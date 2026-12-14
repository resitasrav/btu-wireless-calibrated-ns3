#!/usr/bin/env python3
"""Öğrencinin kendi ortamında P0/P1 pilot doğrulaması (çözüm kodu içermez).

Ortak starter projeleri için; zorunlu matrix.json değiştirilmez.
P09'da iki bant ayrı ayrı kontrol edilir.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

C = 299_792_458.0
METRICS = ("aggregate_throughput_mbps", "pdr_pct", "mean_delay_ms", "jain_fairness")


class PilotError(ValueError):
    pass


def core_args(matrix: dict, case: dict) -> dict:
    return {**matrix.get("base_args", {}), **case.get("args", {})}


def select_pilot_cases(matrix: dict) -> list[dict]:
    """Find one true matched P0/P1 pair per band, with same independent variables."""
    if matrix.get("runner", "common") != "common":
        raise PilotError("P03/P12/P14/P15 özel starter gerektirir; ortak pilot uygulanmaz")
    cases = matrix.get("cases", [])
    if not cases or not matrix.get("runs"):
        raise PilotError("Boş core deney matrisi")
    band_pairs = {}
    for a in cases:
        args0 = core_args(matrix, a)
        if not str(args0.get("modelLabel", "")).startswith("P0-"):
            continue
        compare0 = {k: v for k, v in args0.items()
                    if k not in ("modelLabel", "pathLossExponent")}
        band = float(args0.get("bandGHz", 5))
        for b in cases:
            args1 = core_args(matrix, b)
            if not str(args1.get("modelLabel", "")).startswith("P1-"):
                continue
            compare1 = {k: v for k, v in args1.items()
                        if k not in ("modelLabel", "pathLossExponent")}
            if compare0 == compare1:
                band_pairs.setdefault(band, (a, b))
                break
    if not band_pairs:
        raise PilotError("Diğer değişkenleri aynı olan P0/P1 senaryo çifti bulunamadı")
    chosen = [case for band in sorted(band_pairs) for case in band_pairs[band]]
    if matrix.get("project_id") == "P09" and len(band_pairs) != 2:
        raise PilotError("P09 için iki bantta P0/P1 pilotu bulunmalı")
    return chosen


def friis(f_ghz: float) -> float:
    return 20 * math.log10(4 * math.pi * (f_ghz * 1e9) / C)


def verify_pilot(csv_file: Path, selected: list[dict], matrix: dict, cal: dict, manifest: Path) -> dict:
    if not csv_file.is_file() or not manifest.is_file():
        raise PilotError("Pilot CSV veya tamamlanma manifesti yok")
    meta = json.loads(manifest.read_text(encoding="utf-8"))
    if meta.get("status") != "complete" or meta.get("run_count") != len(selected):
        raise PilotError("Pilot manifesti tamamlanmış koşuları doğrulamıyor")
    with csv_file.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != len(selected):
        raise PilotError(f"Beklenen {len(selected)} satır, bulunan {len(rows)}")
    by_id = {r.get("scenario_id"): r for r in rows}
    if len(by_id) != len(rows) or set(by_id) != {case["scenario_id"] for case in selected}:
        raise PilotError("Pilot senaryo kimlikleri eksik/fazla/tekrarlı")
    expected_run = str(matrix["runs"][0])
    for case in selected:
        args = core_args(matrix, case)
        row = by_id[case["scenario_id"]]
        model = str(args["modelLabel"])
        n = float(cal["n_textbook"] if model.startswith("P0-") else cal["n_median"])
        band = float(args.get("bandGHz", 5))
        if (row.get("project_id") != matrix["project_id"] or
            row.get("model_label") != model or row.get("run") != expected_run):
            raise PilotError(f"Proje/model/run etiketi yanlış: {case['scenario_id']}")
        for key, expected, tolerance in [
            ("band_ghz", band, 1e-6),
            ("distance_m", float(args["distanceM"]), 1e-6),
            ("path_loss_exponent", n, 2e-6),
            ("reference_loss_db", friis(band), 1e-4),
        ]:
            try:
                actual = float(row[key])
            except (KeyError, TypeError, ValueError) as exc:
                raise PilotError(f"CSV'de sayı hatası: {key}, {case['scenario_id']}") from exc
            if not math.isclose(actual, expected, abs_tol=tolerance):
                raise PilotError(
                    f"{case['scenario_id']}: {key}={actual}; beklenen {expected:.6f}"
                )
        for name in METRICS:
            try:
                val = float(row[name])
            except (KeyError, TypeError, ValueError) as exc:
                raise PilotError(f"Eksik/sayısal olmayan KPI: {name}") from exc
            if not math.isfinite(val) or val < 0:
                raise PilotError(f"Geçersiz KPI: {name}={val}")
            if name == "pdr_pct" and val > 100.000001:
                raise PilotError("PDR yüzde 100'ü aşıyor")
            if name == "jain_fairness" and val > 1.000001:
                raise PilotError("Jain fairness 1'i aşıyor")
    if all(float(r["aggregate_throughput_mbps"]) == 0 for r in rows):
        raise PilotError("Bütün pilot throughput değerleri sıfır; önce bağlantıyı inceleyin")
    return {"status": "pilot_pass", "project": matrix["project_id"],
            "calibration_id": cal["calibration_id"], "scenarios": list(by_id),
            "runs": len(rows), "csv": str(csv_file), "manifest": str(manifest)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--ns3-root", type=Path, required=True)
    parser.add_argument("--project", required=True, help="Örn. P06 (P03/P12/P14/P15 hariç)")
    parser.add_argument("--overwrite", action="store_true",
                        help="Yalnız daha önceki pilot çıktısını bilinçli yeniden üretmek için")
    args = parser.parse_args(argv)
    repo = args.repo_root.resolve()
    project = args.project.upper()
    if not re.fullmatch(r"P\d{2}", project):
        raise PilotError("Geçersiz proje kodu; örn. P06")
    matrix = json.loads((repo / "projects" / project / "matrix.json").read_text(encoding="utf-8"))
    if matrix["project_id"] != project:
        raise PilotError("Proje adı ile matrix.project_id uyuşmuyor")
    selected = select_pilot_cases(matrix)
    cal_file = repo / "calibration/outputs/class_calibration_v2.json"
    cal = json.loads(cal_file.read_text(encoding="utf-8"))
    if cal.get("calibration_id") != "class_calibration_v2":
        raise PilotError("Güncel ders kalibrasyonu v2 bulunamadı")
    result_file = repo / "results" / f"{project}_pilot.csv"
    evidence_file = repo / "results" / f"{project}_pilot_check.json"
    if evidence_file.exists() and not args.overwrite:
        raise PilotError("Önceki pilot kaydı korunuyor. Yeniden çalıştırmak için --overwrite gerekir")
    mini = dict(matrix)
    mini["cases"] = selected
    mini["runs"] = [matrix["runs"][0]]
    with tempfile.TemporaryDirectory(prefix=f"{project}-pilot-") as temp:
        temp_matrix = Path(temp) / f"{project}_pilot_matrix.json"
        temp_matrix.write_text(json.dumps(mini, indent=2) + "\n", encoding="utf-8")
        command = [
            sys.executable, str(repo / "scripts/run_matrix.py"),
            "--repo-root", str(repo),
            "--ns3-root", str(args.ns3_root.resolve()),
            "--matrix", str(temp_matrix),
            "--calibration", str(cal_file),
            "--output", str(result_file),
        ]
        if args.overwrite:
            command.append("--overwrite")
        print(f"{project}: {len(selected)} gerçek pilot koşusu; orijinal core matris değişmiyor.", flush=True)
        subprocess.run(command, check=True)
    # Pilot kendi projesini ayrıca kalite kontrol eder; simülasyonun fiziksel
    # doğruluğunu veya öğrenci geliştirme görevinin tamamlanmasını ispatlamaz.
    subprocess.run([sys.executable, str(repo / "scripts/validate_results.py"), str(result_file)],
                   check=True)
    manifest = result_file.with_suffix(result_file.suffix + ".manifest.json")
    result = verify_pilot(result_file, selected, matrix, cal, manifest)
    if evidence_file.exists() and not args.overwrite:
        raise PilotError("Pilot kanıtı zaten var, üzerine yazılmadı")
    evidence_file.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")
    print(f"PASS: {project} kendi ortamı P0/P1 pilotunu geçti. Kanıt: {evidence_file}")
    print(f"Tam core deney: python3 scripts/run_matrix.py --ns3-root {args.ns3_root.resolve()} "
          f"--matrix projects/{project}/matrix.json "
          "--calibration calibration/outputs/class_calibration_v2.json")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (PilotError, OSError, ValueError, json.JSONDecodeError,
            subprocess.CalledProcessError) as exc:
        print(f"PILOT FAILED: {exc}", file=sys.stderr)
        raise SystemExit(2)

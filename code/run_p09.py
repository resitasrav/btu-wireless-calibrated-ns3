#!/usr/bin/env python3
"""P09 (2.4 GHz vs 5 GHz) için güvenli ve tekrarlanabilir ns-3.48 koşu aracı.

Dondurulmuş starter dosyalarını (`ns3/btu-calibrated-wifi.cc` ve
`projects/P09/matrix.json`) doğrudan kullanır; ek olarak:
  - Hafta 7/8 checkpoint'leri için `--scenarios` ve `--runs` alt küme filtresi
    sunar (ayrı `--output` zorunlu kılarak frozen core CSV'yi korur).
  - Yalnızca en az dört geçerli ölçüm grubu içeren ve sınıf tarafından
    onaylanmış resmi kalibrasyonla çalışır; pilot kalibrasyonu kabul etmez.

Örnekler:
  # 1) Tüm 40 core koşuyu dry-run ile kontrol et:
  python3 code/run_p09.py --ns3-root /path/to/ns-3.48 --dry-run

  # 2) Hafta 7 baseline checkpoint (P0 vs P1 tek koşu):
  python3 code/run_p09.py \
    --ns3-root /path/to/ns-3.48 \
    --calibration calibration/outputs/class_calibration_v1.json \
    --scenarios b5p0-d5-P0,b5p0-d5-P1 \
    --runs 1 \
    --output results/raw/P09_baseline_checkpoint.csv

  # 3) Tüm 40 frozen core koşusunu çalıştır:
  python3 code/run_p09.py \
    --ns3-root /path/to/ns-3.48 \
    --calibration calibration/outputs/class_calibration_v1.json \
    --output results/raw/P09_raw.csv
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

C = 299_792_458.0


def friis(freq_ghz: float) -> float:
    return 20.0 * math.log10(4.0 * math.pi * (freq_ghz * 1e9) / C)



def validate_class_calibration(cal: dict, approval: dict, transfer: dict,
                               cal_path: Path, transfer_path: Path):
    if cal.get("status") != "APPROVED_FOR_TEACHING_ONLY":
        raise SystemExit("V2 kalibrasyonunun ders kullanımı onaylı değil.")

    if approval.get("status") != "approved_for_coursework_v2":
        raise SystemExit("V2 resmi onay kaydı geçersiz.")

    if approval.get("calibration_id") != cal.get("calibration_id"):
        raise SystemExit("Kalibrasyon kimliği ile onay kaydı eşleşmiyor.")

    cal_hash = hashlib.sha256(cal_path.read_bytes()).hexdigest()
    if cal_hash != approval.get("sha256"):
        raise SystemExit("V2 kalibrasyon SHA-256 doğrulaması başarısız.")

    transfer_hash = hashlib.sha256(transfer_path.read_bytes()).hexdigest()
    if transfer_hash != approval.get("transfer_sha256"):
        raise SystemExit("V2 transfer SHA-256 doğrulaması başarısız.")

    if transfer.get("status") != "APPROVED_FOR_TEACHING_ONLY":
        raise SystemExit("V2 transfer dosyasının ders kullanımı onaylı değil.")

    if transfer.get("source_calibration_id") != cal.get("calibration_id"):
        raise SystemExit("Transfer dosyasının kaynak kalibrasyon kimliği uyuşmuyor.")

    if transfer.get("transfer_id") != approval.get("transfer_policy_id"):
        raise SystemExit("Transfer kimliği resmi onay kaydıyla eşleşmiyor.")

    groups = cal.get("source_group_ids")
    if not isinstance(groups, list) or len(set(groups)) < 4:
        raise SystemExit("V2 kalibrasyonunda en az dört geçerli grup bulunmalı.")

    for key in ("n_textbook", "n_median", "n_q1", "n_q3"):
        value = cal.get(key)
        if (not isinstance(value, (int, float)) or isinstance(value, bool)
                or not math.isfinite(value) or value <= 0):
            raise SystemExit(f"V2 kalibrasyon değeri geçersiz: {key}")

    checks = (
        ("n_5_p0", cal["n_textbook"]),
        ("n_5_p1", cal["n_median"]),
        ("n_5_p2_group_q1", cal["n_q1"]),
        ("n_5_p3_group_q3", cal["n_q3"]),
    )
    for key, expected in checks:
        actual = transfer.get(key)
        if not isinstance(actual, (int, float)) or not math.isclose(
            actual, expected, rel_tol=0, abs_tol=1e-9
        ):
            raise SystemExit(f"Transfer kalibrasyon değeri uyuşmuyor: {key}")



def resolve(value, cal: dict):
    if not isinstance(value, str) or not value.startswith("$"):
        return value

    mapping = {
        "$N_TEXTBOOK": cal.get("n_textbook", cal.get("p0_n", 2.0)),
        "$N_MEDIAN": cal.get("n_median", cal.get("p1_n")),
        "$N_Q1": cal.get("n_q1", cal.get("p2_n")),
        "$N_Q3": cal.get("n_q3", cal.get("p3_n")),
        "$REF_LOSS": cal.get("reference_loss_db"),
        "$FRIIS_2_4": friis(2.4),
        "$FRIIS_5": friis(5.0),
        "$FRIIS_6": friis(6.0),
    }

    if value not in mapping:
        raise KeyError(f"Unknown placeholder {value}")

    if mapping[value] is None:
        raise SystemExit(
            f"Kalibrasyon bekleniyor: {value} henüz sınıf tarafından onaylanmadı."
        )

    return mapping[value]


def cli_value(v) -> str:
    return "1" if v is True else "0" if v is False else str(v)


def default_ns3_root() -> Path | None:
    env_val = os.environ.get("NS3_ROOT")
    if env_val:
        return Path(env_val).expanduser()
    candidates = [
        Path.home() / "ns3" / "ns-3.48",
        Path.home() / "ns3-workspace" / "ns-allinone-3.48" / "ns-3.48",
        Path.home() / "ns-allinone-3.48" / "ns-3.48",
    ]
    for p in candidates:
        if (p / "ns3").exists():
            return p
    return None


def default_calibration(repo: Path) -> Path:
    return repo / "calibration" / "outputs" / "class_calibration_v2.json"


def main() -> int:
    repo_default = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser(description="P09 frozen matrix runner (ns-3.48)")
    ap.add_argument("--repo-root", type=Path, default=repo_default)
    ap.add_argument(
        "--ns3-root",
        type=Path,
        default=None,
        help="ns-3.48 kök dizini (belirtilmezse $NS3_ROOT veya ~/ns3/ns-3.48 otomatik bulunur).",
    )
    ap.add_argument("--matrix", type=Path, default=None)
    ap.add_argument("--calibration", type=Path, default=None)
    ap.add_argument("--output", type=Path, default=None)
    ap.add_argument("--seed", type=int, default=20261005)
    ap.add_argument(
        "--scenarios",
        type=str,
        default=None,
        help="Virgülle ayrılmış scenario_id filtresi (checkpoint için; --output zorunlu).",
    )
    ap.add_argument(
        "--runs",
        type=str,
        default=None,
        help="Virgülle ayrılmış run numarası filtresi (ör. 1; --output zorunlu).",
    )
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    repo = args.repo_root.resolve()
    ns3_candidate = args.ns3_root.expanduser() if args.ns3_root else default_ns3_root()
    if ns3_candidate is None:
        raise SystemExit(
            "HATA: ns-3.48 dizini bulunamadı. --ns3-root /path/to/ns-3.48 verin "
            "veya NS3_ROOT ortam değişkenini ayarlayın."
        )
    ns3 = ns3_candidate.resolve()
    matrix_path = (args.matrix or (repo / "projects" / "P09" / "matrix.json")).resolve()
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))

    cal_path = (args.calibration or default_calibration(repo)).resolve()
    if not cal_path.exists():
        raise SystemExit(
            f"Resmi sınıf kalibrasyonu bulunamadı: {cal_path}. "
            "Pilot kalibrasyon gerçek deneylerde kullanılamaz."
        )
    cal = json.loads(cal_path.read_text(encoding="utf-8"))

    approval_path = repo / "calibration" / "APPROVED_CORE_CALIBRATION_v2.json"
    transfer_path = repo / "calibration" / "outputs" / "transfer_24_to_5ghz_v2.json"

    if not approval_path.exists() or not transfer_path.exists():
        raise SystemExit("V2 resmi onay veya transfer dosyası bulunamadı.")

    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    transfer = json.loads(transfer_path.read_text(encoding="utf-8"))

    validate_class_calibration(cal, approval, transfer, cal_path, transfer_path)

    cal = {
        **cal,
        "p0_n": cal["n_textbook"],
        "p1_n": cal["n_median"],
    }

    is_subset = bool(args.scenarios or args.runs)
    if is_subset and args.output is None and not args.dry_run:
        raise SystemExit(
            "HATA: --scenarios veya --runs alt kümesi çalıştırırken frozen core CSV'yi "
            "korumak için --output ile ayrı dosya adı belirtin (ör. results/raw/P09_pilot.csv)."
        )

    source = repo / "ns3" / matrix["source"]
    if not source.exists():
        raise SystemExit(f"Starter C++ kaynağı bulunamadı: {source}")

    default_out = repo / "results" / "raw" / f"{matrix['project_id']}_raw.csv"
    output = (args.output or default_out).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if not args.dry_run and output.exists():
        raise SystemExit(
            f"Çıktı dosyası zaten mevcut; üzerine yazılmadı: {output}"
        )

    cases = matrix["cases"]
    if args.scenarios:
        wanted = {s.strip() for s in args.scenarios.split(",") if s.strip()}
        cases = [c for c in cases if c["scenario_id"] in wanted]
        if not cases:
            raise SystemExit(f"Eşleşen scenario_id bulunamadı: {sorted(wanted)}")

    runs = list(matrix["runs"])
    if args.runs:
        wanted_runs = [int(r.strip()) for r in args.runs.split(",") if r.strip()]
        runs = [r for r in runs if r in wanted_runs]
        if not runs:
            raise SystemExit(f"Eşleşen run numarası bulunamadı: {wanted_runs}")

    print(f"Proje:       {matrix['project_id']}")
    print(f"Matrix:      {matrix_path}")
    print(f"Kalibrasyon: {cal_path} (n_textbook={cal.get('n_textbook', 2.0)}, n_median={cal['n_median']})")
    print(f"Kaynak:      {source}")
    print(f"ns-3:        {ns3}")
    print(f"Çıktı:       {output}")
    print(f"Mod:         {'DRY-RUN' if args.dry_run else 'EXECUTION'} ({len(cases)} senaryo x {len(runs)} run = {len(cases) * len(runs)} koşu)")

    target = ns3 / "scratch" / source.name
    if not args.dry_run:
        if not (ns3 / "ns3").exists():
            raise SystemExit(f"Geçerli bir ns-3.48 kökü bulunamadı ('./ns3' yok): {ns3}")
        shutil.copy2(source, target)
        subprocess.run(["./ns3", "build", f"scratch/{source.stem}"], cwd=ns3, check=True)

    total = len(cases) * len(runs)
    done = 0
    for case in cases:
        merged = dict(matrix.get("base_args", {}))
        merged.update(case.get("args", {}))
        merged = {k: resolve(v, cal) for k, v in merged.items()}
        merged["projectId"] = matrix["project_id"]
        merged["scenarioId"] = case["scenario_id"]
        merged["outputCsv"] = str(output)
        merged["seed"] = args.seed
        for run in runs:
            done += 1
            this = dict(merged)
            this["run"] = run
            argstr = " ".join(f"--{k}={cli_value(v)}" for k, v in this.items())
            spec = f"scratch/{source.stem} {argstr}"
            print(f"[{done}/{total}] {spec}")
            if not args.dry_run:
                subprocess.run(["./ns3", "run", spec, "--no-build"], cwd=ns3, check=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

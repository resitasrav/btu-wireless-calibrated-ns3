#!/usr/bin/env python3
"""P09 repo bütünlük, katalog, frozen matrix ve dry-run doğrulama scripti."""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = 299_792_458.0

REQUIRED_PATHS = [
    "README.md",
    "AI_USAGE.md",
    "upstream/starter-version.txt",
    "ns3/btu-calibrated-wifi.cc",
    "code/run_p09.py",
    "scripts/run_matrix.py",
    "scripts/validate_results.py",
    "scripts/aggregate_results.py",
    "scripts/estimate_calibration.py",
    "projects/P09/matrix.json",
    "config/p09_project_card.md",
    "data/raw/L03_lab03_audit.md",
    "data/processed",
    "results/raw",
    "results/summary",
    "calibration/APPROVED_CORE_CALIBRATION_v2.json",
    "calibration/outputs/class_calibration_v2.json",
    "calibration/outputs/transfer_24_to_5ghz_v2.json",
    "scripts/p09_band_analysis.py",
    "scripts/plot_p09_analysis.py",
    "analysis/plot_p09_pilot_v1.py",
    "results/P09_raw.csv",
    "results/P09_summary.csv",
    "figures",
    "report/final_report_outline.md",
    "report/presentation_outline.md",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    errors: list[str] = []
    for rel in REQUIRED_PATHS:
        if not (ROOT / rel).exists():
            errors.append(f"Eksik zorunlu yol: {rel}")

    matrix_path = ROOT / "projects" / "P09" / "matrix.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    assert matrix["project_id"] == "P09"
    assert matrix["runner"] == "common"
    assert matrix["source"] == "btu-calibrated-wifi.cc"
    assert matrix["runs"] == [1, 2, 3, 4, 5]
    assert len(matrix["cases"]) == 8
    assert len(matrix["cases"]) * len(matrix["runs"]) == 40

    bands = {c["args"]["bandGHz"] for c in matrix["cases"]}
    distances = {c["args"]["distanceM"] for c in matrix["cases"]}
    models = {c["args"]["modelLabel"] for c in matrix["cases"]}
    assert bands == {2.4, 5.0}
    assert distances == {5, 15}
    assert models == {"P0-textbook", "P1-calibrated"}
    for c in matrix["cases"]:
        expected_ref = "$FRIIS_2_4" if c["args"]["bandGHz"] == 2.4 else "$FRIIS_5"
        assert c["args"]["referenceLossDb"] == expected_ref

    # Starter katalog bütünlük testi
    subprocess.run([sys.executable, str(ROOT / "tests" / "test_catalog.py")], check=True)

    # Dry-run testi
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "code" / "run_p09.py"),
            "--ns3-root",
            str(ROOT / "ns-3.48-placeholder"),
            "--dry-run",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    run_lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("[")]
    assert len(run_lines) == 40, f"Dry-run 40 komut üretmeliydi, bulunan: {len(run_lines)}"

    # Grafik ortam kontrolü
    subprocess.run(
        [sys.executable, str(ROOT / "analysis" / "plot_p09_pilot_v1.py"), "--check-only"],
        check=True,
    )

    raw_csv = ROOT / "results" / "P09_raw.csv"
    if not raw_csv.exists():
        raw_csv = ROOT / "results" / "raw" / "P09_raw.csv"
    if raw_csv.exists():
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_results.py"), str(raw_csv)],
            check=True,
        )
        print(f"Raw CSV doğrulandı: {raw_csv}")
    else:
        print("Bilgi: P09_raw.csv henüz yok (ns-3.48 koşuları bekleniyor).")

    if errors:
        for e in errors:
            print(f"HATA: {e}", file=sys.stderr)
        return 1

    f24 = 20.0 * math.log10(4.0 * math.pi * 2.4e9 / C)
    f50 = 20.0 * math.log10(4.0 * math.pi * 5.0e9 / C)
    print("P09 PIPELINE VERIFICATION: PASS")
    print(f"  - projects/P09/matrix.json SHA256:  {sha256_file(matrix_path)[:16]}...")
    print(f"  - ns3/btu-calibrated-wifi.cc SHA256:{sha256_file(ROOT / 'ns3/btu-calibrated-wifi.cc')[:16]}...")
    print("  - Core matrix:                      8 senaryo x 5 run = 40 koşu")
    print(f"  - Friis 1 m @ 2.4 GHz:              {f24:.6f} dB")
    print(f"  - Friis 1 m @ 5.0 GHz:              {f50:.6f} dB (fark: +{f50 - f24:.6f} dB)")
    print("  - Dry-run komutları:                40/40 doğrulandı")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

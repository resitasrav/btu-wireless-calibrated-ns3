#!/usr/bin/env python3
"""P09 bant denetimi ve eşleştirilmiş 2.4/5 GHz karşılaştırması."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

C = 299_792_458.0

METRICS = (
    "aggregate_throughput_mbps",
    "pdr_pct",
    "mean_delay_ms",
    "jain_fairness",
)

PAIR_FIELDS = (
    "project_id",
    "model_label",
    "standard",
    "channel_width_mhz",
    "topology",
    "ap_placement",
    "n_sta",
    "distance_m",
    "path_loss_exponent",
    "tx_power_dbm",
    "offered_load_mbps_per_sta",
    "packet_size",
    "enable_rts",
    "rate_manager",
    "data_mode",
    "mobility_speed_mps",
    "seed",
    "run",
)


class AnalysisError(ValueError):
    """P09 analizinde geçersiz veri bulunduğunda kullanılır."""


def friis_1m(band_ghz: float) -> float:
    return 20.0 * math.log10(4.0 * math.pi * band_ghz * 1e9 / C)


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AnalysisError(f"JSON dosyası okunamadı: {path}: {exc}") from exc


def load_calibration(cal_path: Path, transfer_path: Path) -> tuple[dict, dict]:
    cal = read_json(cal_path)
    transfer = read_json(transfer_path)

    if cal.get("calibration_id") != "class_calibration_v2":
        raise AnalysisError("Beklenen class_calibration_v2 kalibrasyonu bulunamadı.")

    if cal.get("status") != "APPROVED_FOR_TEACHING_ONLY":
        raise AnalysisError("Kalibrasyon ders kullanımı için onaylı değil.")

    if cal.get("band_ghz") != "mixed":
        raise AnalysisError("Kalibrasyonun karma bant varsayımı bekleniyor.")

    if transfer.get("transfer_id") != "transfer_24_to_5ghz_v2":
        raise AnalysisError("Beklenen V2 aktarım dosyası bulunamadı.")

    if transfer.get("policy") != "pooled_n_same_across_bands_with_per_band_friis":
        raise AnalysisError("5 GHz aktarım politikası beklenen değerle uyuşmuyor.")

    if transfer.get("source_calibration_id") != cal["calibration_id"]:
        raise AnalysisError("Aktarım dosyası farklı bir kalibrasyona bağlı.")

    expected_transfer = {
        "target_band_ghz": 5.0,
        "reference_distance_m": 1.0,
        "reference_loss_2p4_db": 40.052008,
        "reference_loss_target_db": 46.427183,
        "reference_loss_delta_db": 6.375175,
        "n_5_p0": 2.0,
        "n_5_p1": 0.489060,
    }
    for key, expected_value in expected_transfer.items():
        try:
            actual_value = float(transfer[key])
        except (KeyError, TypeError, ValueError) as exc:
            raise AnalysisError(
                f"Aktarım dosyasında geçersiz veya eksik değer: {key}"
            ) from exc
        if not math.isfinite(actual_value) or not math.isclose(
            actual_value, expected_value, abs_tol=1e-5
        ):
            raise AnalysisError(
                f"Aktarım referans kaybı veya parametresi beklenmiyor: {key}"
            )

    expected = {
        "n_textbook": 2.0,
        "n_median": 0.489060,
    }
    for key, value in expected.items():
        if not math.isclose(float(cal[key]), value, abs_tol=1e-6):
            raise AnalysisError(f"Kalibrasyon değeri beklenmiyor: {key}")

    return cal, transfer


def number(row: dict, field: str, line: int) -> float:
    try:
        value = float(row[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise AnalysisError(f"Satır {line}: {field} sayısal değil veya eksik.") from exc

    if not math.isfinite(value):
        raise AnalysisError(f"Satır {line}: {field} sonlu bir sayı değil.")

    return value


def validate_row(row: dict, line: int, cal: dict) -> None:
    if row.get("project_id") != "P09":
        raise AnalysisError(f"Satır {line}: project_id P09 değil.")

    band = number(row, "band_ghz", line)
    if band not in (2.4, 5.0):
        raise AnalysisError(f"Satır {line}: desteklenmeyen bant {band} GHz.")

    model = row.get("model_label", "")
    if model.startswith("P0-"):
        expected_n = float(cal["n_textbook"])
    elif model.startswith("P1-"):
        expected_n = float(cal["n_median"])
    else:
        raise AnalysisError(f"Satır {line}: beklenmeyen model etiketi {model!r}.")

    distance = number(row, "distance_m", line)
    band_tag = "b2p4" if band == 2.4 else "b5p0"
    model_tag = "P0" if model.startswith("P0-") else "P1"
    expected_scenario = f"{band_tag}-d{distance:g}-{model_tag}"
    actual_scenario = row.get("scenario_id", "")

    if actual_scenario != expected_scenario:
        raise AnalysisError(
            f"Satır {line}: senaryo kimliği {actual_scenario!r}; "
            f"beklenen {expected_scenario!r}."
        )

    actual_n = number(row, "path_loss_exponent", line)
    if not math.isclose(actual_n, expected_n, abs_tol=2e-6):
        raise AnalysisError(
            f"Satır {line}: {model} için n={actual_n}; beklenen {expected_n}."
        )

    expected_loss = friis_1m(band)
    actual_loss = number(row, "reference_loss_db", line)
    if not math.isclose(actual_loss, expected_loss, abs_tol=1e-4):
        raise AnalysisError(
            f"Satır {line}: {band} GHz referans kaybı {actual_loss}; "
            f"beklenen {expected_loss:.6f} dB."
        )

    for metric in METRICS:
        value = number(row, metric, line)
        if value < 0:
            raise AnalysisError(f"Satır {line}: {metric} negatif olamaz.")
        if metric == "pdr_pct" and value > 100.000001:
            raise AnalysisError(f"Satır {line}: PDR yüzde 100'ü aşamaz.")
        if metric == "jain_fairness" and value > 1.000001:
            raise AnalysisError(f"Satır {line}: Jain fairness 1'i aşamaz.")


def pair_key(row: dict) -> tuple:
    return tuple(row.get(field, "") for field in PAIR_FIELDS)


def analyze(input_csv: Path, cal: dict) -> tuple[list[dict], dict]:
    with input_csv.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required = set(PAIR_FIELDS) | {
            "scenario_id", "band_ghz", "reference_loss_db", *METRICS
        }
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise AnalysisError(f"CSV sütunları eksik: {sorted(missing)}")
        rows = list(reader)

    if not rows:
        raise AnalysisError("Girdi CSV dosyası boş.")

    groups = defaultdict(dict)
    seen = set()

    for line, row in enumerate(rows, start=2):
        validate_row(row, line, cal)
        band = number(row, "band_ghz", line)
        key = pair_key(row)

        identity = (key, band)
        if identity in seen:
            raise AnalysisError(f"Satır {line}: aynı koşul ve bant için tekrar var.")
        seen.add(identity)

        groups[key][band] = row

    if len(rows) != 40:
        raise AnalysisError(f"P09 core için 40 satır bekleniyor; bulunan {len(rows)}.")

    if len(groups) != 20:
        raise AnalysisError(
            f"20 eşleştirilmiş koşul bekleniyor; bulunan {len(groups)}."
        )

    paired = []
    for key, bands in sorted(groups.items(), key=lambda item: item[0]):
        if set(bands) != {2.4, 5.0}:
            raise AnalysisError("Bir deney koşulunda 2.4 ve 5 GHz çifti eksik.")

        row24 = bands[2.4]
        row5 = bands[5.0]

        result = {field: row24.get(field, "") for field in PAIR_FIELDS}
        result["scenario_2p4"] = row24["scenario_id"]
        result["scenario_5"] = row5["scenario_id"]
        result["reference_loss_2p4_db"] = row24["reference_loss_db"]
        result["reference_loss_5_db"] = row5["reference_loss_db"]

        for metric in METRICS:
            value24 = float(row24[metric])
            value5 = float(row5[metric])
            result[f"{metric}_2p4"] = f"{value24:.6f}"
            result[f"{metric}_5"] = f"{value5:.6f}"
            result[f"{metric}_diff_5_minus_2p4"] = f"{value5 - value24:.6f}"

        paired.append(result)

    summary = {
        "project": "P09",
        "status": "analysis_pass",
        "calibration_id": cal["calibration_id"],
        "calibration_band_semantics": cal["band_ghz"],
        "n_assumption": (
            "Pooled mixed-band n is applied equally to 2.4 and 5 GHz; "
            "only the 1 m Friis reference loss changes by band."
        ),
        "input_rows": len(rows),
        "matched_pairs": len(paired),
        "reference_loss_2p4_db": friis_1m(2.4),
        "reference_loss_5_db": friis_1m(5.0),
        "reference_loss_delta_db": friis_1m(5.0) - friis_1m(2.4),
        "metrics": {},
    }

    for metric in METRICS:
        differences = [
            float(row[f"{metric}_diff_5_minus_2p4"]) for row in paired
        ]
        summary["metrics"][metric] = {
            "mean_difference_5_minus_2p4": statistics.fmean(differences),
            "sd_of_paired_differences": (
                statistics.stdev(differences) if len(differences) > 1 else 0.0
            ),
            "positive_pairs": sum(value > 0 for value in differences),
            "negative_pairs": sum(value < 0 for value in differences),
            "equal_pairs": sum(value == 0 for value in differences),
        }

    return paired, summary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--calibration", type=Path,
                        default=Path("calibration/outputs/class_calibration_v2.json"))
    parser.add_argument("--transfer", type=Path,
                        default=Path("calibration/outputs/transfer_24_to_5ghz_v2.json"))
    parser.add_argument("--output-prefix", type=Path,
                        default=Path("results/P09_band_analysis"))
    args = parser.parse_args(argv)

    cal, _transfer = load_calibration(args.calibration, args.transfer)
    paired, summary = analyze(args.input_csv, cal)

    paired_path = args.output_prefix.with_name(args.output_prefix.name + "_paired.csv")
    summary_path = args.output_prefix.with_name(args.output_prefix.name + "_summary.json")
    paired_path.parent.mkdir(parents=True, exist_ok=True)

    with paired_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(paired[0]))
        writer.writeheader()
        writer.writerows(paired)

    summary_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"PASS: {summary['input_rows']} satır, {summary['matched_pairs']} eşleştirilmiş çift.")
    print(f"Referans kayıp farkı: {summary['reference_loss_delta_db']:.6f} dB")
    print(f"Eşleştirilmiş CSV: {paired_path}")
    print(f"Özet JSON: {summary_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AnalysisError, OSError, KeyError, ValueError) as exc:
        print(f"ANALYSIS FAILED: {exc}", file=sys.stderr)
        raise SystemExit(2)

#!/usr/bin/env python3
"""P09 eslestirilmis bant farklarini grafik olarak gosterir."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METRICS = {
    "aggregate_throughput_mbps": "Toplam throughput (Mbps)",
    "pdr_pct": "Paket teslim orani (%)",
    "mean_delay_ms": "Ortalama gecikme (ms)",
    "jain_fairness": "Jain adalet indeksi",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paired_csv", type=Path)
    parser.add_argument("--output", type=Path,
                        default=Path("results/P09_band_comparison.png"))
    args = parser.parse_args()

    with args.paired_csv.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise SystemExit("HATA: Eslesmis analiz CSV dosyasi bos.")

    required = {
        "model_label", "distance_m",
        *[f"{metric}_diff_5_minus_2p4" for metric in METRICS],
    }
    missing = required - set(rows[0])
    if missing:
        raise SystemExit(f"Eksik CSV sutunlari: {sorted(missing)}")

    groups = defaultdict(list)
    for row in rows:
        key = (row["model_label"], row["distance_m"])
        groups[key].append(row)

    labels = [
        f"{model}\n{distance} m"
        for model, distance in sorted(groups)
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle(
        "P09 - 5 GHz ve 2.4 GHz Eslesmis Sonuc Farklari\n"
        "(5 GHz - 2.4 GHz)",
        fontsize=14,
    )

    for ax, (metric, title) in zip(axes.flat, METRICS.items()):
        means = []
        errors = []

        for key in sorted(groups):
            differences = [
                float(row[f"{metric}_diff_5_minus_2p4"])
                for row in groups[key]
            ]
            mean = sum(differences) / len(differences)
            if len(differences) > 1:
                variance = sum((x - mean) ** 2 for x in differences) / (
                    len(differences) - 1
                )
                sd = variance ** 0.5
            else:
                sd = 0.0

            means.append(mean)
            errors.append(sd)

        positions = list(range(len(labels)))
        ax.bar(positions, means, yerr=errors, capsize=4)
        ax.axhline(0, linewidth=1)
        ax.set_title(title)
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, rotation=15, ha="right")
        ax.set_ylabel("Ortalama eslesmis fark")
        ax.grid(axis="y", alpha=0.25)

    fig.text(
        0.5, 0.01,
        "Hata cubuklari eslesmis farklarin standart sapmasini gosterir. "
        "Gecikmede negatif fark 5 GHz lehinedir.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=180, bbox_inches="tight")
    plt.close(fig)

    print(f"Grafik olusturuldu: {args.output}")


if __name__ == "__main__":
    main()

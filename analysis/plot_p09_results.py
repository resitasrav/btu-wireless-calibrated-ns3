#!/usr/bin/env python3
"""P09 (2.4 GHz vs 5 GHz) için tekrarlanabilir grafik üretim scripti.

`scripts/aggregate_results.py` çıktısı olan gerçek özet CSV'den zorunlu P09
grafiklerini üretir:
  1. fig1_throughput_band_distance.png : Toplam Throughput (Mbps) ± %95 GA
  2. fig2_pdr_band_distance.png        : Packet Delivery Ratio (%) ± %95 GA
  3. fig3_delay_band_distance.png      : Ortalama Gecikme (ms) ± %95 GA
  4. fig4_p09_dashboard_coverage.png   : 2x2 kapsam özeti (Throughput, PDR,
                                         Delay, Jain Fairness & 5 m -> 15 m trend)

Kullanım:
  python3 analysis/plot_p09_results.py \
    --summary results/summary/P09_summary.csv \
    --out-dir figures
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REQUIRED_SUMMARY_COLS = {
    "project_id",
    "scenario_id",
    "model_label",
    "band_ghz",
    "distance_m",
    "replicates",
    "aggregate_throughput_mbps_mean",
    "aggregate_throughput_mbps_ci95",
    "pdr_pct_mean",
    "pdr_pct_ci95",
    "mean_delay_ms_mean",
    "mean_delay_ms_ci95",
    "jain_fairness_mean",
    "jain_fairness_ci95",
}

METHOD_FOOTNOTE = (
    "Not: Her bant kendi 1 m Friis referans kaybını kullanır (2.4 GHz: 40.05 dB, 5.0 GHz: 46.43 dB). "
    "P1 (calibrated) için 5 GHz sınıf medyan n değerinin 2.4 GHz'de kullanımı kontrollü senaryo varsayımıdır."
)

COLORS = {
    (2.4, "P0-textbook"): "#1f77b4",
    (2.4, "P1-calibrated"): "#6baed6",
    (5.0, "P0-textbook"): "#d95f02",
    (5.0, "P1-calibrated"): "#fdae6b",
}

LABELS = {
    (2.4, "P0-textbook"): "2.4 GHz — P0 (Textbook, n=2.0)",
    (2.4, "P1-calibrated"): "2.4 GHz — P1 (Calibrated, median n)",
    (5.0, "P0-textbook"): "5.0 GHz — P0 (Textbook, n=2.0)",
    (5.0, "P1-calibrated"): "5.0 GHz — P1 (Calibrated, median n)",
}


def load_summary(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(
            f"Özet CSV bulunamadı: {path}\n"
            "Önce ns-3 koşularını tamamlayıp scripts/aggregate_results.py çalıştırın."
        )
    df = pd.read_csv(path)
    missing = REQUIRED_SUMMARY_COLS - set(df.columns)
    if missing:
        raise SystemExit(f"Özet CSV içinde zorunlu sütunlar eksik: {sorted(missing)}")
    df["band_ghz"] = pd.to_numeric(df["band_ghz"])
    df["distance_m"] = pd.to_numeric(df["distance_m"])
    return df


def plot_grouped_bar(
    ax: plt.Axes,
    df: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str,
    ylim: tuple[float, float] | None = None,
) -> None:
    distances = sorted(df["distance_m"].unique())
    series_order = [
        (2.4, "P0-textbook"),
        (2.4, "P1-calibrated"),
        (5.0, "P0-textbook"),
        (5.0, "P1-calibrated"),
    ]
    x = np.arange(len(distances), dtype=float)
    width = 0.18

    for idx, (band, model) in enumerate(series_order):
        sub = df[(np.isclose(df["band_ghz"], band)) & (df["model_label"] == model)]
        means, cis = [], []
        for d in distances:
            row = sub[np.isclose(sub["distance_m"], d)]
            if row.empty:
                means.append(np.nan)
                cis.append(0.0)
            else:
                means.append(float(row[f"{metric}_mean"].iloc[0]))
                cis.append(float(row[f"{metric}_ci95"].iloc[0]))
        offset = (idx - 1.5) * width
        bars = ax.bar(
            x + offset,
            means,
            width,
            yerr=cis,
            capsize=4,
            label=LABELS[(band, model)],
            color=COLORS[(band, model)],
            edgecolor="#222222",
            linewidth=0.6,
        )
        for bar, val in zip(bars, means):
            if not np.isnan(val):
                ax.annotate(
                    f"{val:.2f}",
                    xy=(bar.get_x() + bar.get_width() / 2.0, bar.get_height()),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=7.5,
                )

    ax.set_xticks(x)
    ax.set_xticklabels([f"{int(d) if float(d).is_integer() else d} m" for d in distances])
    ax.set_xlabel("AP–İstemci Mesafesi (ring yarıçapı)")
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    if ylim is not None:
        ax.set_ylim(*ylim)


def save_single_metric_figure(
    df: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str,
    out_path: Path,
    ylim: tuple[float, float] | None = None,
) -> None:
    fig, ax = plt.subplots(figsize=(8.4, 5.0), dpi=300)
    plot_grouped_bar(ax, df, metric, ylabel, title, ylim=ylim)
    ax.legend(frameon=True, fontsize=8.5, loc="best")
    fig.text(0.5, 0.01, METHOD_FOOTNOTE, ha="center", fontsize=7.5, color="#444444")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def save_dashboard(df: pd.DataFrame, out_path: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(13.0, 9.0), dpi=300)
    plot_grouped_bar(
        axes[0, 0],
        df,
        "aggregate_throughput_mbps",
        "Aggregate Throughput (Mbps)",
        "A) Toplam Throughput (Mean ± %95 GA)",
    )
    plot_grouped_bar(
        axes[0, 1],
        df,
        "pdr_pct",
        "Packet Delivery Ratio (%)",
        "B) Paket Teslim Oranı — PDR (Mean ± %95 GA)",
        ylim=(0, 108),
    )
    plot_grouped_bar(
        axes[1, 0],
        df,
        "mean_delay_ms",
        "Ortalama Gecikme (ms)",
        "C) Ortalama Uçtan Uca Gecikme (Mean ± %95 GA)",
    )
    plot_grouped_bar(
        axes[1, 1],
        df,
        "jain_fairness",
        "Jain Fairness Index",
        "D) İstemciler Arası Adillik — Jain Index (Mean ± %95 GA)",
        ylim=(0, 1.12),
    )

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        ncol=2,
        frameon=True,
        fontsize=9,
        bbox_to_anchor=(0.5, 0.965),
    )
    fig.suptitle(
        "P09: 2.4 GHz vs 5.0 GHz Performans ve Kapsama Trendi (ns-3.48, 802.11ax, 20 MHz, 10 STA)",
        fontsize=12,
        fontweight="bold",
        y=0.995,
    )
    fig.text(0.5, 0.01, METHOD_FOOTNOTE, ha="center", fontsize=8, color="#444444")
    fig.tight_layout(rect=(0, 0.03, 1, 0.91))
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description="P09 sonuç grafiklerini üretir.")
    ap.add_argument(
        "--summary",
        type=Path,
        default=Path("results/summary/P09_summary.csv"),
        help="scripts/aggregate_results.py tarafından üretilen özet CSV yolu",
    )
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=Path("figures"),
        help="Grafiklerin kaydedileceği klasör",
    )
    ap.add_argument(
        "--check-only",
        action="store_true",
        help="Yalnız Python/matplotlib/pandas bağımlılıklarını kontrol eder ve çıkar.",
    )
    args = ap.parse_args()

    if args.check_only:
        print(
            f"PLOT ENV PASS: matplotlib={matplotlib.__version__}, "
            f"pandas={pd.__version__}, numpy={np.__version__}"
        )
        return 0

    df = load_summary(args.summary)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    outputs = [
        (
            "aggregate_throughput_mbps",
            "Aggregate Throughput (Mbps)",
            "P09 — 2.4 GHz vs 5.0 GHz: Toplam Throughput (Mean ± %95 GA)",
            args.out_dir / "fig1_throughput_band_distance.png",
            None,
        ),
        (
            "pdr_pct",
            "Packet Delivery Ratio (%)",
            "P09 — 2.4 GHz vs 5.0 GHz: Packet Delivery Ratio (Mean ± %95 GA)",
            args.out_dir / "fig2_pdr_band_distance.png",
            (0, 108),
        ),
        (
            "mean_delay_ms",
            "Ortalama Gecikme (ms)",
            "P09 — 2.4 GHz vs 5.0 GHz: Ortalama Gecikme (Mean ± %95 GA)",
            args.out_dir / "fig3_delay_band_distance.png",
            None,
        ),
    ]

    for metric, ylabel, title, path, ylim in outputs:
        save_single_metric_figure(df, metric, ylabel, title, path, ylim=ylim)
        print(f"Üretildi: {path}")

    dash = args.out_dir / "fig4_p09_dashboard_coverage.png"
    save_dashboard(df, dash)
    print(f"Üretildi: {dash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

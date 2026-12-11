#!/usr/bin/env python3
"""P09 (2.4 GHz vs 5 GHz) için tekrarlanabilir grafik üretim scripti.

`scripts/aggregate_results.py` çıktısı olan gerçek özet CSV'den zorunlu P09
grafiklerini üretir:
  1. fig1_throughput_band_distance.png : Toplam Throughput (Mbps) ± %95 GA
  2. fig2_pdr_band_distance.png        : Packet Delivery Ratio (%) ± %95 GA
  3. fig3_delay_band_distance.png      : Ortalama Gecikme (ms) ± %95 GA
  4. fig4_p09_dashboard_coverage.png   : 2x2 kapsam özeti (Throughput, PDR,
                                         Delay, Jain Fairness & 5 m -> 15 m trend)
  5. fig5_p09_line_trends.png          : 2x2 çizgi trend grafiği (Link Bütçesi
                                         Prx, Throughput, PDR, Gecikme vs Mesafe)

Kullanım:
  python3 analysis/plot_p09_results.py \
    --summary results/summary/P09_summary.csv \
    --out-dir figures
"""
from __future__ import annotations

import argparse
import math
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

LINE_STYLES = {
    (2.4, "P0-textbook"): ("-", "o"),
    (2.4, "P1-calibrated"): ("--", "s"),
    (5.0, "P0-textbook"): ("-", "o"),
    (5.0, "P1-calibrated"): ("--", "s"),
}

C_LIGHT = 299_792_458.0


def friis_1m_db(freq_ghz: float) -> float:
    return 20.0 * math.log10(4.0 * math.pi * (freq_ghz * 1e9) / C_LIGHT)


def build_labels(df: pd.DataFrame) -> dict[tuple[float, str], str]:
    p0_n = 2.0
    p1_n = None
    if "path_loss_exponent" in df.columns:
        p0_rows = df[df["model_label"] == "P0-textbook"]["path_loss_exponent"].dropna()
        p1_rows = df[df["model_label"] == "P1-calibrated"]["path_loss_exponent"].dropna()
        if not p0_rows.empty:
            p0_n = float(p0_rows.iloc[0])
        if not p1_rows.empty:
            p1_n = float(p1_rows.iloc[0])
    p1_tag = f"n={p1_n:.3f}" if p1_n is not None else "median n"
    return {
        (2.4, "P0-textbook"): f"2.4 GHz — P0 (Textbook, n={p0_n:.1f})",
        (2.4, "P1-calibrated"): f"2.4 GHz — P1 (Calibrated, {p1_tag})",
        (5.0, "P0-textbook"): f"5.0 GHz — P0 (Textbook, n={p0_n:.1f})",
        (5.0, "P1-calibrated"): f"5.0 GHz — P1 (Calibrated, {p1_tag})",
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
    if "path_loss_exponent" in df.columns:
        df["path_loss_exponent"] = pd.to_numeric(df["path_loss_exponent"])
    return df


def plot_grouped_bar(
    ax: plt.Axes,
    df: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str,
    ylim: tuple[float, float] | None = None,
) -> None:
    labels = build_labels(df)
    distances = sorted(df["distance_m"].unique())
    series_order = [
        (2.4, "P0-textbook"),
        (2.4, "P1-calibrated"),
        (5.0, "P0-textbook"),
        (5.0, "P1-calibrated"),
    ]
    x = np.arange(len(distances), dtype=float)
    width = 0.18
    max_top = 0.0

    for idx, (band, model) in enumerate(series_order):
        sub = df[(np.isclose(df["band_ghz"], band)) & (df["model_label"] == model)]
        means, cis = [], []
        for d in distances:
            row = sub[np.isclose(sub["distance_m"], d)]
            if row.empty:
                means.append(np.nan)
                cis.append(0.0)
            else:
                m_val = float(row[f"{metric}_mean"].iloc[0])
                c_val = float(row[f"{metric}_ci95"].iloc[0])
                means.append(m_val)
                cis.append(c_val)
                max_top = max(max_top, m_val + c_val)
        offset = (idx - 1.5) * width
        bars = ax.bar(
            x + offset,
            means,
            width,
            yerr=cis,
            capsize=4,
            label=labels[(band, model)],
            color=COLORS[(band, model)],
            edgecolor="#222222",
            linewidth=0.6,
        )
        for bar, val, ci in zip(bars, means, cis):
            if not np.isnan(val):
                ax.annotate(
                    f"{val:.2f}",
                    xy=(bar.get_x() + bar.get_width() / 2.0, bar.get_height() + ci),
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
    elif max_top > 0:
        ax.set_ylim(0, max_top * 1.15)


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


def plot_metric_lines(
    ax: plt.Axes,
    df: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str,
) -> None:
    labels = build_labels(df)
    distances = sorted(df["distance_m"].unique())
    series_order = [
        (2.4, "P0-textbook"),
        (2.4, "P1-calibrated"),
        (5.0, "P0-textbook"),
        (5.0, "P1-calibrated"),
    ]
    jitters = {
        (2.4, "P0-textbook"): -0.15,
        (2.4, "P1-calibrated"): -0.05,
        (5.0, "P0-textbook"): 0.05,
        (5.0, "P1-calibrated"): 0.15,
    }
    all_low, all_high = [], []
    for band, model in series_order:
        sub = df[(np.isclose(df["band_ghz"], band)) & (df["model_label"] == model)]
        xs, ys, cis = [], [], []
        for d in distances:
            row = sub[np.isclose(sub["distance_m"], d)]
            if not row.empty:
                m_val = float(row[f"{metric}_mean"].iloc[0])
                c_val = float(row[f"{metric}_ci95"].iloc[0])
                xs.append(float(d) + jitters[(band, model)])
                ys.append(m_val)
                cis.append(c_val)
                all_low.append(m_val - c_val)
                all_high.append(m_val + c_val)
        ls, mk = LINE_STYLES[(band, model)]
        ax.errorbar(
            xs,
            ys,
            yerr=cis,
            label=labels[(band, model)],
            color=COLORS[(band, model)],
            linestyle=ls,
            marker=mk,
            markersize=6.5,
            linewidth=2.0,
            capsize=4,
            markeredgecolor="#222222",
            markeredgewidth=0.6,
        )

    ax.set_xticks(distances)
    ax.set_xticklabels([f"{int(d) if float(d).is_integer() else d} m" for d in distances])
    ax.set_xlim(min(distances) - 1.5, max(distances) + 1.5)
    if all_low and all_high:
        lo, hi = min(all_low), max(all_high)
        span = max(hi - lo, 1e-4)
        pad = span * 0.25
        ax.set_ylim(lo - pad, hi + pad)
    ax.set_xlabel("AP–İstemci Mesafesi (ring yarıçapı)")
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.4)


def plot_link_budget_lines(ax: plt.Axes, df: pd.DataFrame) -> None:
    labels = build_labels(df)
    distances = sorted(df["distance_m"].unique())
    tx_power_dbm = (
        float(pd.to_numeric(df["tx_power_dbm"]).iloc[0])
        if "tx_power_dbm" in df.columns
        else 18.0
    )
    d_curve = np.linspace(1.0, max(distances) + 2.0, 200)
    series_order = [
        (2.4, "P0-textbook"),
        (2.4, "P1-calibrated"),
        (5.0, "P0-textbook"),
        (5.0, "P1-calibrated"),
    ]
    for band, model in series_order:
        sub = df[(np.isclose(df["band_ghz"], band)) & (df["model_label"] == model)]
        if sub.empty:
            continue
        n_val = float(sub["path_loss_exponent"].iloc[0])
        ref_db = friis_1m_db(band)
        prx_curve = tx_power_dbm - (ref_db + 10.0 * n_val * np.log10(d_curve))
        prx_pts = [tx_power_dbm - (ref_db + 10.0 * n_val * math.log10(d)) for d in distances]
        ls, mk = LINE_STYLES[(band, model)]
        ax.plot(
            d_curve,
            prx_curve,
            color=COLORS[(band, model)],
            linestyle=ls,
            linewidth=2.0,
            label=labels[(band, model)],
        )
        ax.scatter(
            distances,
            prx_pts,
            color=COLORS[(band, model)],
            marker=mk,
            s=46,
            edgecolors="#222222",
            linewidths=0.7,
            zorder=5,
        )

    ax.set_xticks([1.0] + distances)
    ax.set_xticklabels([f"{int(d) if float(d).is_integer() else d} m" for d in ([1.0] + distances)])
    ax.set_xlabel("Mesafe d (m)")
    ax.set_ylabel("Teorik Alınan Güç Prx (dBm)")
    ax.set_title("A) Link Bütçesi — Log-Distance Alınan Güç Eğrisi", fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.4)


def save_line_trends(df: pd.DataFrame, out_path: Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.2), dpi=300)
    plot_link_budget_lines(axes[0, 0], df)
    plot_metric_lines(
        axes[0, 1],
        df,
        "aggregate_throughput_mbps",
        "Aggregate Throughput (Mbps)",
        "B) Toplam Throughput Trendi (Mean ± %95 GA, Yakınlaştırılmış)",
    )
    plot_metric_lines(
        axes[1, 0],
        df,
        "pdr_pct",
        "Packet Delivery Ratio (%)",
        "C) PDR Trendi (Mean ± %95 GA, Yakınlaştırılmış)",
    )
    plot_metric_lines(
        axes[1, 1],
        df,
        "mean_delay_ms",
        "Ortalama Gecikme (ms)",
        "D) Ortalama Gecikme Trendi (Mean ± %95 GA, Yakınlaştırılmış)",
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
        "P09: 2.4 GHz vs 5.0 GHz Çizgi Trend Analizi (ns-3.48, 802.11ax, 20 MHz, 10 STA)",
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

    lines_fig = args.out_dir / "fig5_p09_line_trends.png"
    save_line_trends(df, lines_fig)
    print(f"Üretildi: {lines_fig}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# P09 Analiz ve Tekrarlanabilir Grafik Akışı

Bu klasör, `results/raw/P09_raw.csv` ham simülasyon çıktısından özet istatistiklerin (`mean`, `sd`, `%95 CI`) ve rapor/sunum grafiklerinin sıfırdan yeniden üretilmesini sağlar.

## 1. Bütünlük ve Dry-Run Kontrolü (ns-3 gerektirmeden çalışır)

```bash
python3 analysis/verify_p09_pipeline.py
```

## 2. Ham Sonuçları Doğrulama

```bash
python3 scripts/validate_results.py results/raw/P09_raw.csv
```

## 3. Tekrarları Özetleme (Mean, SD, %95 Güven Aralığı)

```bash
python3 scripts/aggregate_results.py results/raw/P09_raw.csv \
  --output results/summary/P09_summary.csv
```

## 4. Rapor ve Sunum Grafiklerini Üretme

```bash
python3 analysis/plot_p09_results.py \
  --summary results/summary/P09_summary.csv \
  --out-dir figures
```

Üretilen dosyalar (`figures/`):
- `fig1_throughput_band_distance.png`
- `fig2_pdr_band_distance.png`
- `fig3_delay_band_distance.png`
- `fig4_p09_dashboard_coverage.png`

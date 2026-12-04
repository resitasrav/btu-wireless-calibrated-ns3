# Final Sunum Planı — P09 (Maksimum 5 Slayt • 5 dk + 2 dk Q&A)

**Şartname Kuralı (§11):** En fazla **5 slayt**, en fazla **5 dakika** anlatım + **2 dakika** Q&A. Uzun teori özeti yapılmaz; yapılan deney, nicel kanıtlar ve sınırlar anlatılır.

---

## Slayt 1 — Problem ve Araştırma Sorusu (~45 sn)
- P09: Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz (Reşit Asrav & Esma Öztürk)
- Bant başına 1 m Friis kaybı (`40.05 dB` vs `46.43 dB`) ve ölçüm-temelli `n` (`P1`) altında performans ve kapsama farkı.

## Slayt 2 — Kalibrasyon ve ns-3.48 Kurulumu (~60 sn)
- `class_calibration_v1` (`P0: n=2.0`, `P1: n=median`), `A != ReferenceLoss`, bant başına 1 m Friis.
- `projects/P09/matrix.json`: `802.11ax`, `20 MHz`, `10 STA ring`, `18 dBm`, `2 Mbps/STA UDP`, `{2.4, 5.0 GHz} × {5, 15 m} × {P0, P1} × 5 run` (40 koşu).
- Şeffaf varsayım notu: 5 GHz sınıf `n` değeri 2.4 GHz'de kontrollü senaryo varsayımı olarak kullanılmıştır.

## Slayt 3 — Ana Sonuç: Throughput ve Kapsama Trendi (~75 sn)
- Görsel: `figures/fig1_throughput_band_distance.png` (Mean ± %95 GA).
- `[SİMÜLASYON SONRASI DOLDURULACAK]`

## Slayt 4 — İkinci Sonuç: PDR, Gecikme ve Yorum (~60 sn)
- Görsel: `figures/fig2_pdr_band_distance.png` & `figures/fig3_delay_band_distance.png` (veya `fig4_p09_dashboard_coverage.png`).
- Alınan güç düşüşü → MCS adaptasyonu → gecikme / paket kaybı ilişkisi.

## Slayt 5 — Sonuç, Sınırlılıklar ve Reproducibility (~60 sn)
- Ana çıkarım (`[SİMÜLASYON SONRASI DOLDURULACAK]`).
- Sınırlılıklar: İzole tek-BSS (gerçek hayatta 2.4 GHz yoğun parazitli), ortak `n` varsayımı, sabit 20 MHz, shadowing yok.
- Reproducibility: `ns-3.48`, starter commit/SHA, `class_calibration_v1`, doğrulanmış ham CSV, tek komutla figür üretimi ve `AI_USAGE.md`.

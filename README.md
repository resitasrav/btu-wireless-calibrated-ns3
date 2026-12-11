# P09 — Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz

**Bursa Teknik Üniversitesi — Kablosuz Ağlar Dönem Projesi (2026–2027)**  
**Proje Kodu:** `P09` (PHY / Propagation • Seviye: Intermediate / Orta • Core Koşu: 40)  
**Grup Üyeleri:** Reşit ASRAV (`23360859080`) & Esma ÖZTÜRK (`23360859021`) — Eski Lab Grubu: `L03`

> **Gizlilik Kuralı:** Bu depo, ders notlandırması tamamlanana kadar **private GitHub repository** olarak tutulur. Ortak public starter repo (`https://github.com/ifs5/btu-wireless-calibrated-ns3`) yalnızca kaynak referansıdır; çözümler public repoya push edilmez.

---

## 1. Araştırma Sorusu ve Core Deney Matrisi

**Araştırma Sorusu:**  
*Frequency-dependent 1 m reference loss ve measurement-informed distance exponent tutarlı ele alındığında 2.4 GHz ve 5.0 GHz aynı ağ koşulları altında throughput, PDR, gecikme ve kapsama trendi açısından nasıl karşılaştırılır?*

- **Frozen Matrix Kaynağı:** [`projects/P09/matrix.json`](projects/P09/matrix.json) (onaysız değiştirilmez)
- **Ortak Starter C++ Motoru:** [`ns3/btu-calibrated-wifi.cc`](ns3/btu-calibrated-wifi.cc) (`ns-3.48`)
- **Sabit Koşullar:** `802.11ax`, `20 MHz`, `nSta = 10` (`ring` topoloji, AP merkezde), `txPower = 18 dBm`, `2 Mbps/STA` UDP (`packetSize = 1200 B`), `IdealWifiManager`, `simulationTimeS = 10 s`, `seed = 20261005`, `runs = [1, 2, 3, 4, 5]`.
- **1 m Friis Referans Kaybı:** `2.4 GHz -> 40.052008 dB` (`$FRIIS_2_4`), `5.0 GHz -> 46.427183 dB` (`$FRIIS_5`), teorik fark `+6.375175 dB`.

| `scenario_id` | Bant (GHz) | Mesafe (m) | 1 m Friis `ReferenceLoss` (dB) | Model | Koşu (`runs`) |
|---|---:|---:|---:|---|---|
| `b2p4-d5-P0` | 2.4 | 5 | `40.052008` | `P0-textbook` (`n=2.0`) | 1..5 |
| `b2p4-d5-P1` | 2.4 | 5 | `40.052008` | `P1-calibrated` (`$N_MEDIAN`) | 1..5 |
| `b2p4-d15-P0` | 2.4 | 15 | `40.052008` | `P0-textbook` (`n=2.0`) | 1..5 |
| `b2p4-d15-P1` | 2.4 | 15 | `40.052008` | `P1-calibrated` (`$N_MEDIAN`) | 1..5 |
| `b5p0-d5-P0` | 5.0 | 5 | `46.427183` | `P0-textbook` (`n=2.0`) | 1..5 |
| `b5p0-d5-P1` | 5.0 | 5 | `46.427183` | `P1-calibrated` (`$N_MEDIAN`) | 1..5 |
| `b5p0-d15-P0` | 5.0 | 15 | `46.427183` | `P0-textbook` (`n=2.0`) | 1..5 |
| `b5p0-d15-P1` | 5.0 | 15 | `46.427183` | `P1-calibrated` (`$N_MEDIAN`) | 1..5 |

---

## 2. Kritik Bilimsel Sınır (P09 Özel Kuralı)

- **Week 3 kesim noktası `A` (dBm) ≠ ns-3 `ReferenceLoss` (dB):** Core akışta `ReferenceDistance = 1 m` ve `ReferenceLoss = ilgili frekansta 1 m Friis kaybı` kullanılır; ölçümden taşınan temel parametre `n` değeridir.
- **Ortak `n` Varsayımı:** 5 GHz ölçümlerinden gelen sınıf medyan `n` değerinin 2.4 GHz'de kullanılması yalnızca **ortak geometri altında kontrollü senaryo varsayımıdır**; *"2.4 GHz ayrıca ölçülerek kalibre edildi"* şeklinde raporlanamaz.
- **Kalibrasyon Durumu:** `calibration/outputs/calibrated-channel.json` pilot/sentetik demo dosyasıdır; gerçek deneylerde kullanılmaz. Eğitmenin yayımlayacağı resmî dosya `calibration/outputs/class_calibration_v1.json` konumunda bulunmalıdır. Gerçek deneyler için `calibration_status` değeri `approved`, en az 4 farklı geçerli grup ve geçerli `p0_n` ile `p1_n` değerleri zorunludur. Onaylı dosya henüz yayımlanmadığı için gerçek core koşuları beklemededir.

---

## 3. Depo Düzeni

```text
btu-wireless-calibrated-ns3/
├── README.md                          # P09 proje özeti ve reproducibility rehberi
├── AI_USAGE.md                        # Zorunlu AI/LLM şeffaflık ve doğrulama kaydı
├── upstream/starter-version.txt       # Starter sürüm, ns-3.48 ve SHA-256 kayıtları
├── ns3/btu-calibrated-wifi.cc         # Dondurulmuş ortak ns-3.48 starter C++ kodu
├── code/run_p09.py                    # P09 güvenli çalıştırma aracı (checkpoint + resmî kalibrasyon doğrulaması)
├── scripts/                           # Starter scriptleri (run_matrix, validate, aggregate, estimate)
├── projects/P09/                      # Dondurulmuş P09 matrix.json ve starter README
├── config/p09_project_card.md         # P09 proje kartı ve parametre özeti
├── calibration/                       # Ölçüm şablonu ve kalibrasyon JSON çıktıları
├── data/
│   ├── raw/L03_lab03_audit.md         # Eski L03 Lab 03 ölçüm denetim raporu
│   └── processed/                     # İşlenmiş ölçüm çıktıları
├── results/
│   ├── raw/                           # Dry-run planı ve ham ns-3 CSV çıktıları (elle düzenlenmez)
│   └── summary/                       # Mean, SD ve %95 GA özet CSV çıktıları
├── analysis/
│   ├── verify_p09_pipeline.py         # Otomatik bütünlük, katalog ve 40 koşuluk dry-run kontrolü
│   └── plot_p09_results.py            # Tekrarlanabilir grafik üretim scripti
├── figures/                           # Script ile üretilen rapor/sunum grafikleri
├── report/                            # Final rapor (6–8 sf) ve sunum (≤5 slayt) taslakları
└── docs/                              # Ders belgeleri + P09_CHECKLIST.md & P09_ENVIRONMENT_SETUP.md
```

---

## 4. Hızlı Komutlar (Reproducibility)

### 4.1. Bütünlük, Katalog ve Dry-Run Kontrolü

```bash
python3 analysis/verify_p09_pipeline.py
python3 code/run_p09.py --dry-run
```

**Önemli:** `--dry-run` dâhil `code/run_p09.py` kullanımları resmî kalibrasyon dosyasının bulunmasını ve doğrulamadan geçmesini gerektirir. Onaylanmamış veya eksik kalibrasyonla deney başlatılmaz.

*(Not: `code/run_p09.py`, `--ns3-root` verilmediğinde `$NS3_ROOT` ortam değişkenini veya `~/ns3/ns-3.48` dizinini otomatik algılar.)*

P09 için sabit RNG seed değeri `20261005`'tir. Core deney planı 8 senaryo × 5 bağımsız run olmak üzere 40 koşudan oluşur. Mevcut sonuç CSV dosyasının üzerine yazılmaz; yeni koşular için ayrı çıktı dosyası kullanılmalıdır.


### 4.2. Hafta 7 Baseline Checkpoint (P0 vs P1)

```bash
python3 code/run_p09.py \
  --calibration calibration/outputs/class_calibration_v1.json \
  --scenarios b5p0-d5-P0,b5p0-d5-P1 \
  --runs 1 \
  --output results/raw/P09_baseline_checkpoint.csv
```

### 4.3. Tüm 40 Core Koşusu, Doğrulama, Özet ve Grafik Üretimi

```bash
python3 code/run_p09.py \
  --calibration calibration/outputs/class_calibration_v1.json \
  --output results/raw/P09_raw.csv

python3 scripts/validate_results.py results/raw/P09_raw.csv

python3 scripts/aggregate_results.py results/raw/P09_raw.csv \
  --output results/summary/P09_summary.csv

python3 analysis/plot_p09_results.py \
  --summary results/summary/P09_summary.csv \
  --out-dir figures
```

---

## 5. İlgili Proje Belgeleri

- Ekip iş planı ve görev dağılımı: [`docs/P09_WORK_PLAN.md`](docs/P09_WORK_PLAN.md)
- Takip ve milestone listesi: [`docs/P09_CHECKLIST.md`](docs/P09_CHECKLIST.md)
- WSL2 / Ubuntu `ns-3.48` kurulum rehberi: [`docs/P09_ENVIRONMENT_SETUP.md`](docs/P09_ENVIRONMENT_SETUP.md)
- L03 ölçüm denetimi: [`data/raw/L03_lab03_audit.md`](data/raw/L03_lab03_audit.md)
- AI kullanım kaydı: [`AI_USAGE.md`](AI_USAGE.md)
- Dersin orijinal kılavuzları: [`docs/REPO_KULLANIMI.md`](docs/REPO_KULLANIMI.md), [`docs/PROJECT_SPEC.md`](docs/PROJECT_SPEC.md), [`docs/AI_POLICY.md`](docs/AI_POLICY.md), [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md)

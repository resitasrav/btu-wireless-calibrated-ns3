# P09 Proje Takip ve Teslim Kontrol Listesi

**Ekip:** Reşit ASRAV (`23360859080`) & Esma ÖZTÜRK (`23360859021`)  
**Proje:** `P09` — 2.4 GHz vs 5 GHz (40 Core Koşu • Intermediate)

---

## 1. İlk Checkpoint İçin Zorunlu Kanıtlar (Şartname §15)

- [ ] GitHub deposunun **Private** olduğu ve hem Reşit hem Esma'nın (gerektiğinde eğitmenin) erişimi doğrulandı.
- [x] `upstream/starter-version.txt` oluşturuldu ve canlı upstream HEAD SHA (`bafa42b6...`) + Linux LF SHA-256 hash'leri işlendi.
- [x] Week 3 `L03` ölçüm denetimi (`data/raw/L03_lab03_audit.md`) hazırlandı.
- [ ] Eski `L03` grubunun ham satır-bazlı CSV ölçüm dosyası bulunup `data/raw/` içine eklendi *(Görev: Esma Öztürk)*.
- [x] Atanan `P09` `projects/P09/matrix.json` dosyasının 40 koşuluk `--dry-run` çıktısı (`results/raw/p09_dry_run_plan.txt`) üretildi.
- [ ] Eğitmen `class_calibration_v1` dosyasını yayımladığında `calibration/outputs/class_calibration_v1.json` olarak eklendi ve SHA-256 hash'i `upstream/starter-version.txt` içine işlendi.
- [ ] **En geç Hafta 7:** Gerçek `ns-3.48` üzerinde en az bir `P0` ve bir `P1` baseline koşusu (`results/raw/P09_baseline_checkpoint.csv`) çalıştırılıp doğrulandı.
- [x] İlk `AI_USAGE.md` kaydı oluşturuldu.

---

## 2. Haftalık Milestone Planı (Hafta 5–14)

| Hafta | Hedef / Milestone | Somut Kanıt | Durum |
|---|---|---|---|
| 5 | Öneri formu teslimi ve L03 kaynak bildirimi | Teslim edilen tercih formu | Tamamlandı |
| 6 | P09 atama onayı; repo düzeni; `class_calibration_v1` bekleme; ns-3.48 kurulum ve dry-run | `p09_dry_run_plan.txt`, `~/ns3/ns-3.48` smoke-test PASS | Tamamlandı (kalibrasyon bekleniyor) |
| 7 | Calibration checkpoint: en az bir `P0` ve bir `P1` baseline koşusu + ilk kontrol grafiği | `results/raw/P09_baseline_checkpoint.csv` | Bekliyor |
| 8 | Pilot deney: bir core senaryonun 5 tekrarı (`runs=1..5`) | `results/raw/P09_pilot.csv` + ilk yorum | Bekliyor |
| 9–10 | Ana deney kampanyası: 40 frozen core koşusunun tamamı (`8 senaryo × 5 run`) | `results/raw/P09_raw.csv` + düzenli commit geçmişi | Bekliyor |
| 11 | Checkpoint: core matrisin en az %60'ı (≥24 koşu) tamamlanmış + ön grafikler | `results/summary/P09_summary.csv` + ön figürler | Bekliyor |
| 12 | 40/40 core koşuyu `scripts/validate_results.py` ile doğrula; **yalnız bundan sonra** opsiyonel +5 uzantı (kontrollü 2.4 GHz ölçümü + ayrı `n` fiti) | Doğrulanmış core CSV + (opsiyonel) `P09_extension_*.csv` | Bekliyor |
| 13 | Final private repo freeze; 6–8 sayfa teknik rapor, ham/özet CSV, grafikler ve güncel `AI_USAGE.md` teslimi | `report/` PDF + frozen repo | Bekliyor |
| 14 | Final sunumu (en fazla 5 slayt, 5 dk anlatım + 2 dk Q&A; her iki öğrenci de savunur) | Sunum PDF/PPTX | Bekliyor |

---

## 3. Sözlü Savunma (Q&A) Hazırlık Soruları

1. **Friis ve `ReferenceLoss`:** Neden Week 3'te fit ettiğimiz `A = -37.14 dBm` değerini ns-3 `ReferenceLoss` parametresine yazmıyoruz? 2.4 GHz (`40.05 dB`) ile 5.0 GHz (`46.43 dB`) arasındaki `6.38 dB` fark fiziksel olarak nereden gelir?
2. **Yol Kaybı Üssü (`n`):** `pathLossExponent` değerini `2.0`'dan `P1` sınıf medyanına çıkardığımızda 5 m ve 15 m'de alınan güç, MCS seçimi (`IdealWifiManager`), throughput, PDR ve delay nasıl değişir?
3. **P09 Sınırı:** 5 GHz ölçümlerinden gelen sınıf medyan `n` değerini 2.4 GHz'de kullanmak neden *"2.4 GHz ölçümle kalibre edildi"* anlamına gelmez? Gerçek iç mekânda 2.4 GHz'i olumsuz etkileyen ve tek-BSS simülasyonda bulunmayan faktörler nelerdir?
4. **Seed ve Run Ayrımı:** Neden her senaryoda `seed = 20261005` sabit tutulup `run = 1..5` değiştiriliyor? `%95` güven aralığı nasıl hesaplandı?
5. **Tekrarlanabilirlik:** `figures/fig1_throughput_band_distance.png` grafiğini sıfırdan hangi komutlarla yeniden üretirsiniz?

# P09 Ekip İş Planı ve Görev Dağılımı

**Proje:** `P09` — Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz (40 Core Koşu • Intermediate)  
**Ekip Üyeleri:**
- **Reşit ASRAV** (`23360859080`) — *Simülasyon Altyapısı, `ns-3.48` Koşuları, Veri İşleme & Reproducibility*
- **Esma ÖZTÜRK** (`23360859021`) — *Ölçüm/Kalibrasyon Denetimi, Metodoloji, Raporlama, Tartışma & Sunum*

> **Temel Kural:** Her iki ekip üyesinin de depoda düzenli commit geçmişi bulunmalı, final raporu birlikte gözden geçirilmeli ve Hafta 14 sözlü savunmasında (Q&A) tüm temel kavramlar iki üye tarafından da savunulabilmelidir.

## Deneylerin Başlatılma Koşulları

- P09 gerçek simülasyonları, eğitmen tarafından yayımlanan resmî sınıf kalibrasyonu onaylanmadan başlatılmamalıdır.
- Kullanılacak dosya `calibration/outputs/class_calibration_v1.json` olmalıdır.
- Kalibrasyon dosyasında `calibration_status` değeri `approved` olmalı ve en az 4 farklı geçerli grup bulunmalıdır.
- `p0_n` ve `p1_n` değerleri geçerli olmalıdır. Pilot veya sentetik veriler resmî kalibrasyon yerine kullanılmamalıdır.
- P09 deneylerinde sabit RNG seed değeri `20261005` olarak kullanılacaktır.
- Core deney planı 8 senaryo × 5 bağımsız run olmak üzere toplam 40 koşudur. Opsiyonel 2.4 GHz uzantısı ancak bu 40 koşu tamamlanıp doğrulandıktan sonra yürütülebilir.


---

## 1. Reşit ASRAV — Görev Listesi

| Öncelik / Hafta | Görev | Somut Çıktı / Dosya | Durum |
|---|---|---|---|
| **Hafta 6 (Şimdi)** | GitHub deposunun **Private** ayarını doğrula ve Esma Öztürk'ü collaborator olarak ekle | GitHub erişimi | Yapılacak |
| **Hafta 6 (Tamamlandı)** | Linux (`Ubuntu 24.04`) üzerinde `ns-3.48` (`~/ns3/ns-3.48`) derleme, smoke-test ve pipeline doğrulaması | `code/run_p09.py`, `upstream/starter-version.txt`, `results/raw/p09_dry_run_plan.txt` | Tamamlandı |
| **Hafta 6–7** | Eğitmen resmî `class_calibration_v1` dosyasını yayımladığında repoya ekle ve SHA-256 hash'ini kaydet | `calibration/outputs/class_calibration_v1.json`, `upstream/starter-version.txt` | Eğitmen bekleniyor |
| **Hafta 7** | Baseline checkpoint koşusu (`b5p0-d5-P0`, `b5p0-d5-P1`, `run=1`) + doğrulama | `results/raw/P09_baseline_checkpoint.csv` | Bekliyor |
| **Hafta 8** | Pilot deney: 1 tam core senaryo (`runs=1..5`, ör. `b5p0-d15-P1`) + ilk sayısal kontrol | `results/raw/P09_pilot.csv` | Bekliyor |
| **Hafta 9–11** | Tüm 40 frozen core koşusunun (`8 senaryo × 5 run`) yürütülmesi, şema doğrulaması, özet istatistik ve grafik üretimi | `results/raw/P09_raw.csv`, `results/summary/P09_summary.csv`, `figures/fig1..4.png` | Bekliyor |
| **Hafta 11–13** | Final raporun teknik bölümlerini yaz: **§4 Simülasyon Kurulumu**, **§5 Sonuçlar & Tablolar**, **§9 Reproducibility & `AI_USAGE.md`** | `report/` | Bekliyor |
| **Hafta 13–14** | Sunum **Slayt 2** (Kurulum & Kalibrasyon) ve **Slayt 3** (Throughput & Kapsama Trendi) + teknik Q&A | Sunum PDF/PPTX | Bekliyor |

---

## 2. Esma ÖZTÜRK — Görev Listesi

| Öncelik / Hafta | Görev | Somut Çıktı / Dosya | Durum |
|---|---|---|---|
| **Hafta 6 (Acil)** | Private GitHub deposuna erişimi doğrula, repoyu klonla ve `docs/P09_CHECKLIST.md`, `data/raw/L03_lab03_audit.md`, `data/raw/week02_class_audit.md` dosyalarını incele | İlk doğrulama / commit | Yapılacak |
| **Hafta 6–7 (Acil)** | Eski `L03` grubunun Lab 03 ham satır-bazlı CSV ölçüm dosyasını bul, `calibration/raw/measurement_template.csv` şemasına uygun biçimde ekle ve `estimate_calibration.py` ile doğrula *(ham dosya yoksa denetim notunu kesinleştir)* | `data/raw/L03_los_measurements.csv`, `data/processed/L03_calibration_check.json` | Yapılacak |
| **Hafta 7–8** | Final raporun simülasyon-öncesi taslak bölümlerini yaz: **§1 Problem & Motivasyon**, **§2 Araştırma Sorusu & Hipotezler (H1–H3)**, **§3 Ölçüm & Kalibrasyon Yöntemi** (`A ≠ ReferenceLoss` ve P09 ortak `n` varsayımı dâhil) | `report/` | Yapılacak |
| **Hafta 8–10** | **§8 Kaynakça** bölümünü yalnız gerçekten incelenen resmî kaynaklarla hazırla (`ns-3.48` Wi-Fi / Propagation dokümantasyonu, IEEE 802.11ax, Friis/log-distance) | `report/` | Yapılacak |
| **Hafta 11–12** | Üretilen `results/summary/P09_summary.csv` ve `figures/` çıktılarını bağımsız çapraz kontrol et; **§6 Tartışma & Sınırlılıklar** (2.4 GHz komşu BSS paraziti, 3 örtüşmeyen kanal, ortak `n` sınırı, shadowing eksikliği), **§7 Sonuç** ve **Özet (Abstract)** bölümlerini yaz | `report/` | Bekliyor |
| **Hafta 13–14** | 6–8 sayfalık final raporun son düzenleme/biçimlendirmesi ve en fazla 5 slaytlık sunumun hazırlanması; **Slayt 1** (Problem/Soru), **Slayt 4** (PDR/Gecikme Yorumu), **Slayt 5** (Sınırlılıklar & Sonuç) anlatımı + Q&A | Final Rapor PDF & Sunum PDF/PPTX | Bekliyor |

---

## 3. Ortak Görevler ve Haftalık Senkronizasyon

1. **Hafta 12 — Opsiyonel Bonus (+0…5 Puan, yalnız 40/40 core bittikten sonra):**
   - Birlikte kontrollü bir **2.4 GHz LOS ölçüm seti** toplanır (tek BSSID, sabit kanal, gerçek dBm, en az 5 mesafe × 5 tekrar).
   - `scripts/estimate_calibration.py --band-ghz 2.4` ile ayrı `n_2_4` fiti çıkarılıp ayrı etiketli uzantı koşusu (`results/raw/P09_extension_2p4.csv`) olarak core sonuçlarla kıyaslanır.
2. **Git İş Akışı (Çakışmayı Önlemek İçin):**
   - Çalışmaya başlamadan önce her zaman `git pull --rebase origin master` çalıştırın.
   - Reşit ağırlıklı olarak `code/`, `results/`, `figures/`, `upstream/` üzerinde; Esma ağırlıklı olarak `data/`, `report/` üzerinde çalışır (ortak dosya düzenlemelerinde kısa haberleşme yapılır).
   - `ns-3.48` klasörü ve büyük zip/arşiv dosyaları **asla** commit edilmez.
3. **Şeffaflık ve Savunma:**
   - Her iki üye de kullandığı AI desteklerini `AI_USAGE.md` içine tarih ve doğrulama yöntemiyle işler.
   - Hafta 14 öncesi `docs/P09_CHECKLIST.md §3` içindeki 5 sözlü savunma sorusu birlikte prova edilir.

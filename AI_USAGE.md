# AI Kullanım Beyanı (`AI_USAGE.md`)

Bu dosya, BTÜ Kablosuz Ağlar (2026–2027) **AI / LLM Kullanım Politikası** (`docs/AI_POLICY.md`) gereği proje sürecindeki önemli yapay zekâ kullanımlarını şeffaf ve doğrulanabilir biçimde kayıt altına alır.

> **Temel İlke:** Hiçbir ölçüm, simülasyon koşusu, ham CSV sonucu, güven aralığı veya akademik kaynak AI tarafından uydurulmamıştır. Tüm simülasyon sonuçları yalnızca gerçek `ns-3.48` koşularından elde edilir.

---

## Kayıt 1 — P09 Çalışma Ortamı, Runner Wrapper, Analiz Altyapısı ve L03 Denetimi

- **Araç:** Antigravity (Gemini)
- **Tarih:** 2026-12-04
- **Amaç:** Atanan `P09 (2.4 GHz vs 5 GHz)` projesi için bu reponun ders şartnamesi (`v1.0`/`v2.0`) ve `docs/REPO_KULLANIMI.md` gereksinimlerine uygun hale getirilmesi; starter dosyalarını bozmadan P09 koşu/doğrulama/grafik scriptlerinin, L03 ölçüm denetiminin ve rapor/sunum taslaklarının hazırlanması.
- **Etkilenen dosya / analiz:**
  - `README.md`, `.gitignore`, `upstream/starter-version.txt`, `config/p09_project_card.md`
  - `code/run_p09.py`
  - `analysis/plot_p09_results.py`, `analysis/verify_p09_pipeline.py`, `analysis/README.md`
  - `data/raw/L03_lab03_audit.md`
  - `docs/P09_CHECKLIST.md`, `docs/P09_ENVIRONMENT_SETUP.md`
  - `report/final_report_outline.md`, `report/presentation_outline.md`
- **AI ne önerdi?**
  - Dondurulmuş starter dosyalarına (`ns3/btu-calibrated-wifi.cc`, `projects/P09/matrix.json`, `scripts/*`) dokunmadan `upstream/`, `code/`, `config/`, `data/`, `results/raw/`, `results/summary/`, `analysis/`, `figures/`, `report/` yapısının eklenmesi ve `.gitignore` dosyasının private repo sonuçlarını takip edecek biçimde güncellenmesi.
  - `code/run_p09.py` ile Hafta 7/8 checkpoint alt küme koşularının (`--scenarios`, `--runs`) core CSV'den ayrı tutulması ve starter'daki sentetik demo kalibrasyonla yanlışlıkla core koşu yapılmasını engelleyen koruma eklenmesi.
  - `analysis/plot_p09_results.py` ile `scripts/aggregate_results.py` çıktısından throughput, PDR, gecikme ve 2×2 kapsama/adillik grafiklerinin `%95` GA ile üretilmesi.
  - `Resit_Asrav_23360859080_lab03.pdf` verisi üzerinde bağımsız OLS regresyon doğrulaması (`n = 2.63`) ve tespit edilen eksikliklerin `data/raw/L03_lab03_audit.md` dosyasına kaydedilmesi.
- **Nasıl doğruladık?**
  - `tests/test_catalog.py` ve `analysis/verify_p09_pipeline.py` çalıştırılarak starter katalog bütünlüğü, dondurulmuş `projects/P09/matrix.json` ve `ns3/btu-calibrated-wifi.cc` SHA-256 değerleri, 40/40 dry-run komutları, 1 m Friis kayıpları (`40.052008 dB` vs `46.427183 dB`) ve Python grafik ortamı doğrulandı.
  - Lab 03 PDF'deki 5 mesafe ortalaması üzerinden Python ile bağımsız regresyon hesaplanarak `n = 2.6289` ve `A = -37.13 dBm` değerleri teyit edildi.
- **İnsan tarafından yapılan değişiklik / karar:**
  - Çalışma doğrudan mevcut `btu-wireless-calibrated-ns3` reposu içine alındı; ekip üyeleri (Reşit Asrav & Esma Öztürk) değişiklikleri inceleyip private GitHub reposuna push edecek ve gerçek `ns-3.48` koşuları ile `class_calibration_v1` eklendikçe yeni kayıtlar ekleyecektir.

---

## Kayıt 2 — Hafta 2 Sınıf Ölçüm Paketi (`Ölçümler.zip`) Çıkarma, Denetim ve Fit Doğrulaması

- **Araç:** Antigravity (Gemini)
- **Tarih:** 2026-12-05
- **Amaç:** Eğitmen tarafından paylaşılan `Ölçümler.zip` arşivindeki 5 ham CSV dosyasını repo içine uygun şekilde yerleştirmek, arşivi temizlemek, Şartname v2 §4.1 kriterleriyle denetlemek ve geçerli dBm setlerini `scripts/estimate_calibration.py` ile analiz etmek.
- **Etkilenen dosya / analiz:**
  - `data/raw/w02/*.csv` (5 ham CSV orijinal haliyle çıkarıldı; `data/raw/Ölçümler.zip` silindi)
  - `data/raw/week02_class_audit.md`
  - `data/processed/w02_valid_5ghz.csv`, `data/processed/w02_5ghz_fit.json`, `data/processed/w02_5ghz_units.csv`
  - `data/processed/w02_valid_2p4ghz.csv`, `data/processed/w02_2p4ghz_fit.json`, `data/processed/w02_2p4ghz_units.csv`
- **AI ne önerdi?**
  - Windows MAX_PATH sınırından kaçınmak için ham dosyaların `data/raw/w02/` altında orijinal haliyle saklanması.
  - Yalnız yüzde (`%`) içeren 3 dosyanın reddedilmesi (`% -> dBm` dönüşümü yapılmaması) ve yalnız gerçek dBm içeren 2 setin anonimleştirilmiş `unit_id` ile ortak şemaya aktarılması.
  - Yalnız 1 adet geçerli 5 GHz dBm seti olduğundan bu çıktının resmi `class_calibration_v1` yerine konulmayıp `data/processed/` altında denetim çıktısı olarak tutulması.
- **Nasıl doğruladık?**
  - 5 CSV dosyasının tamamı satır satır incelendi (Excel BSSID autofill hatası ve boş `signal_dbm` sütunları doğrudan dosya içeriğinden teyit edildi).
  - Resmî `scripts/estimate_calibration.py` doğrudan çalıştırılarak `W02_G01_5GHZ` (`n = 1.650886`, `R² = 0.8925`) ve `W02_U02_2P4GHZ` (`n = 1.978643`, `R² = 0.8736`) çıktıları üretildi.
- **İnsan tarafından yapılan değişiklik / karar:**
  - Denetim sonuçları ekip tarafından incelenecek; eğitmen resmi `class_calibration_v1` sürümünü yayımladığında core simülasyonlar o dosya ile yürütülecektir.

---

## Kayıt 3 — Linux Ortam Geçişi, `ns-3.48` Entegrasyonu ve Smoke-Test Doğrulaması

- **Araç:** Antigravity (Gemini)
- **Tarih:** 2026-12-05
- **Amaç:** Windows'tan Ubuntu 24.04 Linux ortamına geçiş sonrası genel depo/ortam kontrollerini yapmak, mevcut `~/ns3/ns-3.48` kurulumunu P09 akışına bağlamak, canlı upstream commit SHA ve Linux LF hash kayıtlarını güncellemek ve `btu-calibrated-wifi.cc` üzerinde ilk gerçek `ns-3.48` derleme + smoke-test doğrulamasını gerçekleştirmek.
- **Etkilenen dosya / analiz:**
  - `code/run_p09.py` (`$NS3_ROOT` ve `~/ns3/ns-3.48` otomatik algılama eklendi)
  - `upstream/starter-version.txt` (canlı upstream `main` commit `bafa42b6...`, Linux ortam bilgisi ve LF/CRLF SHA-256 kayıtları)
  - `results/raw/p09_dry_run_plan.txt` (Linux yolları ve temiz UTF-8 LF çıktısıyla yenilendi)
  - `README.md`, `docs/P09_ENVIRONMENT_SETUP.md`, `docs/P09_CHECKLIST.md`, `docs/P09_WORK_PLAN.md`
- **AI ne önerdi?**
  - Dondurulmuş starter dosyalarına dokunmadan `code/run_p09.py` içine `--ns3-root` varsayılan otomatik algılaması eklenmesi.
  - `~/ns3/ns-3.48` altında `scratch/btu-calibrated-wifi` derlenip sentetik demo kalibrasyonla yalnız `/tmp/p09_smoke_test.csv` üzerine 1 koşuluk smoke-test yapılıp `scripts/validate_results.py` ile doğrulanması ve geçici dosyanın temizlenmesi (core `results/raw/` kirletilmeden).
- **Nasıl doğruladık?**
  - `git ls-remote` ile `https://github.com/ifs5/btu-wireless-calibrated-ns3` canlı HEAD commit'i (`bafa42b6afea29bb14fc11b501900e02f63d7a28`) alındı.
  - `~/ns3/ns-3.48` üzerinde `ns3.48-btu-calibrated-wifi-default` derlendi ve `b5p0-d5-P0` (`run=1`) smoke-test koşusu `validate_results.py` ile (`PASS: 1 satır`) doğrulandı.
  - `python3 analysis/verify_p09_pipeline.py` çalıştırılarak tüm pipeline ve katalog bütünlüğü (`PASS`) teyit edildi.
- **İnsan tarafından yapılan değişiklik / karar:**
  - Değişiklikler Linux çalışma ortamında doğrulandı; resmî `class_calibration_v1.json` yayımlandığında gerçek Hafta 7 baseline checkpoint ve 40 core koşusu bu ortamdan yürütülecektir.

---

## Kayıt 4 — (Şablon — Sonraki Önemli Kullanım İçin)

- **Araç:**
- **Tarih:**
- **Amaç:**
- **Etkilenen dosya / analiz:**
- **AI ne önerdi?**
- **Nasıl doğruladık?**
- **İnsan tarafından yapılan değişiklik / karar:**

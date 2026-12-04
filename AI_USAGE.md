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

## Kayıt 2 — (Şablon — Sonraki Önemli Kullanım İçin)

- **Araç:**
- **Tarih:**
- **Amaç:**
- **Etkilenen dosya / analiz:**
- **AI ne önerdi?**
- **Nasıl doğruladık?**
- **İnsan tarafından yapılan değişiklik / karar:**

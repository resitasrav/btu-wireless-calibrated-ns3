# AI Kullanım Beyanı (`AI_USAGE.md`)

Bu dosya, P09 projesinde alınan önemli yapay zekâ desteğini özetler. Öneriler ekip tarafından değerlendirilmiş; uygulanan işlemler proje ortamında kontrol edilmiştir. Simülasyon ve ölçüm sonuçları gerçek proje dosyalarından ve çalıştırmalardan alınmıştır.

## Kayıt 1 — Proje Ortamı ve Çalışma Planı

- **Tarih / araç:** 2026-12-04 / Antigravity (Gemini)
- **Amaç:** P09 gereksinimlerini anlamak ve proje çalışma ortamını planlamak.
- **Etkilenen dosya:** `README.md`, `code/run_p09.py`, `docs/P09_CHECKLIST.md`
- **AI ne önerdi?** Proje dosyalarının düzenlenmesi ve pilot/core çalışmalarının birbirinden ayrı yürütülmesi konusunda öneriler sundu.
- **Ne yaptık?** Öneriler proje yapısı ve ders gereksinimleriyle karşılaştırıldı; uygun görülen düzenlemeler ekip tarafından yapıldı.
- **Kontrol kanıtı:** Proje kontrol scriptleri ve katalog testleri.

## Kayıt 2 — Ölçüm Dosyalarının İncelenmesi

- **Tarih / araç:** 2026-12-05 / Antigravity (Gemini)
- **Amaç:** Hafta 2 ölçüm dosyalarının incelenmesi ve uygun verilerin belirlenmesi.
- **Etkilenen dosya:** `data/raw/w02/`, `data/raw/week02_class_audit.md`, `data/processed/`
- **AI ne önerdi?** Ölçüm dosyalarının biçim ve içerik bakımından kontrol edilmesini, yeterli olmayan verilerin resmî kalibrasyon olarak kullanılmamasını önerdi.
- **Ne yaptık?** CSV dosyaları incelendi ve geçerli veri setleri analiz edildi. Yetersiz veri resmî kalibrasyon olarak kullanılmadı.
- **Kontrol kanıtı:** Ham CSV dosyaları ve `scripts/estimate_calibration.py` analiz çıktıları.

## Kayıt 3 — Linux Ortamı ve Teknik Sorunlar

- **Tarih / araç:** 2026-12-05 / Antigravity (Gemini)
- **Amaç:** Linux ortamında ns-3.48 kurulum ve çalıştırma sürecindeki teknik sorunları gidermek.
- **Etkilenen dosya:** `code/run_p09.py`, `upstream/starter-version.txt`
- **AI ne önerdi?** ns-3.48 çalışma yolunun yapılandırılması ve geçici bir smoke-test ile ortamın kontrol edilmesi konusunda öneriler sundu.
- **Ne yaptık?** Çalışma ortamı yapılandırıldı ve tek koşuluk smoke-test gerçekleştirildi.
- **Kontrol kanıtı:** Derleme/çalıştırma çıktısı ve `scripts/validate_results.py` doğrulaması.

## Kayıt 4 — Pilot Çalışma Kontrolleri

- **Tarih / araç:** 2026-12-12 / Antigravity (Gemini)
- **Amaç:** Resmî kalibrasyon beklenirken pilot koşuların ayrı tutulması ve sonuçların kontrol edilmesi.
- **Etkilenen dosya:** `code/run_p09.py`, `analysis/plot_p09_pilot_v1.py`, `results/pilot_v1/`
- **AI ne önerdi?** Pilot koşuların resmî core sonuçlarından ayrı kaydedilmesi ve pilot çıktılarının analiz edilmesi için teknik öneriler sundu.
- **Ne yaptık?** Pilot modu kullanılarak 40 koşu gerçekleştirildi; ham sonuçlar doğrulandı ve özetlendi.
- **Kontrol kanıtı:** `results/pilot_v1/raw/P09_pilot_raw.csv`, `scripts/validate_results.py` çıktısı ve pilot analiz dosyaları. Bu koşular resmî core deney olarak değerlendirilmedi.

## Kayıt 5 — Kod Hataları ve Genel Planlama Desteği

- **Tarih / araç:** 2026-12-04 – 2026-12-14 / ChatGPT
- **Amaç:** Kod hatalarını ayıklamak, karmaşık teknik sorunları çözmek ve genel çalışma planını netleştirmek.
- **Etkilenen dosya:** İlgili kaynak kodları ve yapılandırma dosyaları.
- **AI ne önerdi?** Hata mesajlarının olası nedenleri, hata ayıklama adımları ve teknik çözüm önerileri sundu; proje aşamalarının sıralanmasına yardımcı oldu.
- **Ne yaptık?** Öneriler incelendi ve uygun görülenler proje ortamında denendi.
- **Kontrol kanıtı:** İlgili derleme, çalıştırma ve birim test çıktıları.

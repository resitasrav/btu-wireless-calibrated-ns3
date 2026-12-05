# P09 Görevlendirmeler

**Proje:** `P09` — 2.4 GHz vs 5 GHz (40 Core Koşu)  
**Ayrıntılı plan:** [`docs/P09_WORK_PLAN.md`](docs/P09_WORK_PLAN.md) • **Takip listesi:** [`docs/P09_CHECKLIST.md`](docs/P09_CHECKLIST.md)

---

## Reşit ASRAV (`23360859080`)
- [ ] GitHub deposunun **Private** olduğunu doğrula ve Esma Öztürk'ü collaborator olarak ekle.
- [ ] Eğitmen yayımlayınca `calibration/outputs/class_calibration_v1.json` dosyasını ekle ve SHA-256 hash'ini `upstream/starter-version.txt` içine işle.
- [ ] **Hafta 7:** `b5p0-d5-P0` ve `b5p0-d5-P1` (`run=1`) baseline checkpoint koşusunu çalıştır (`results/raw/P09_baseline_checkpoint.csv`) ve doğrula.
- [ ] **Hafta 8:** 1 tam core senaryo için 5 tekrarlı pilot koşu yap (`results/raw/P09_pilot.csv`).
- [ ] **Hafta 9–11:** `code/run_p09.py` ile tüm 40 core koşusunu tamamla (`results/raw/P09_raw.csv`), `validate_results.py`, `aggregate_results.py` ve `plot_p09_results.py` ile özet + grafikleri üret.
- [ ] **Rapor & Sunum:** Raporun **§4 Simülasyon Kurulumu**, **§5 Sonuçlar/Tablolar**, **§9 Reproducibility** bölümlerini yaz; sunumda **Slayt 2–3** kısmını anlat.

---

## Esma ÖZTÜRK (`23360859021`)
- [ ] Private GitHub deposuna erişimi doğrula, repoyu klonla ve `data/raw/L03_lab03_audit.md` ile `data/raw/week02_class_audit.md` denetimlerini incele.
- [ ] **Hafta 6–7 (Öncelikli):** Eski `L03` Lab 03 ham satır-bazlı CSV dosyasını bulup `calibration/raw/measurement_template.csv` formatında `data/raw/L03_los_measurements.csv` olarak ekle ve `estimate_calibration.py` ile kontrol et *(yoksa denetim notunu netleştir)*.
- [ ] **Hafta 7–8:** Raporun simülasyon-öncesi bölümlerini yaz: **§1 Problem & Motivasyon**, **§2 Araştırma Sorusu & Hipotezler**, **§3 Ölçüm & Kalibrasyon Yöntemi** (`A ≠ ReferenceLoss` ve ortak `n` varsayımı dâhil).
- [ ] **Hafta 8–10:** **§8 Kaynakça** bölümünü yalnız doğrulanmış resmî kaynaklarla hazırla (`ns-3.48`, IEEE 802.11ax, Friis/log-distance).
- [ ] **Hafta 11–12:** `P09_summary.csv` ve grafikleri çapraz kontrol et; **§6 Tartışma & Sınırlılıklar**, **§7 Sonuç** ve **Özet (Abstract)** bölümlerini yaz.
- [ ] **Rapor & Sunum:** 6–8 sayfa final raporun son düzenlemesini ve en fazla 5 slaytlık sunumu hazırla; sunumda **Slayt 1, 4 ve 5** kısımlarını anlat.

---

## Ortak Görevler
- [ ] **Hafta 12 (Opsiyonel +5 Puan):** Yalnız 40/40 core koşu bittikten sonra birlikte kontrollü **2.4 GHz LOS ölçümü** alıp ayrı `n` uzantısı yap.
- [ ] Her önemli AI desteğini `AI_USAGE.md` dosyasına işle.
- [ ] Çalışmadan önce `git pull --rebase origin master` yap; Hafta 14 öncesi sözlü savunma (Q&A) sorularını birlikte prova et.

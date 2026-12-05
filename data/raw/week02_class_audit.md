# Hafta 2 Sınıf Ölçüm Verileri Denetimi (`data/raw/w02/`)

Bu rapor, eğitmen tarafından paylaşılan `Ölçümler.zip` arşivinden çıkarılan 5 adet ham CSV dosyasının (`data/raw/w02/`) ders şartnamesi (`v2.0 §4.1` — 6 geçerlilik koşulu) kapsamında denetim sonuçlarını özetler.

> **Önemli Notlar:**
> - Ham CSV dosyaları `data/raw/w02/` altında **hiç değiştirilmeden** korunmuştur.
> - Ders kuralı gereği sinyal yüzdesinden (`%`) dBm'e keyfi dönüşüm **yapılmamıştır**.
> - Geçerli dBm verileri anonimleştirilmiş `unit_id` ile ortak şemaya (`data/processed/w02_valid_*.csv`) aktarılıp `scripts/estimate_calibration.py` ile bağımsız olarak fit edilmiştir.

---

## 1. Dosya Bazlı Denetim Tablosu (Şartname v2 §4.1 Kriterleri)

| Dosya (`data/raw/w02/`) | Grup / Cihaz | Bant / Kanal | BSSID | ≥3 Mesafe & ≥3 Tekrar? | Gerçek dBm? | Kabul? | Ret Nedeni / Denetim Notu |
|---|---|---|---|---|---|---|---|
| `Week02_RSSI_Measurements_Template.csv` | Grup 1 / Mac | `5 GHz / ch 149` | `5e:85:aa:bb:e3:a8` (sabit) | Evet (1,2,4,8,12 m × 5) | **Evet** (`-51..-75 dBm`) | **GEÇERLİ (5 GHz)** | Tek BSSID, sabit bant/kanal, gerçek dBm + noise (`-94 dBm`). |
| `Week02_RSSI_Measurements_MuratDemirbas.csv` | Hotspot / MacBook (`en0`) | `2.4 GHz / ch 1` (1–8 m), `ch 11` (12 m) | `4a:a4:2f:7e:0b:1f` (sabit) | Evet (1,2,4,8,12 m × 5) | **Evet** (`-48..-71 dBm`) | **KOŞULLU / 2.4 GHz** | Gerçek 2.4 GHz dBm verisi; ancak kampüs AP'si değil (iPhone hotspot) ve 12 m'de kanal `ch 1 -> ch 11` değişmiş. 5 GHz sınıf kalibrasyonuna **katılmaz**; P09 2.4 GHz karşılaştırmasında referans/sınır tartışması için değerlidir. |
| `Week02_RSSI_Measurements_grup4.csv` | Group 4 / Windows 11 | `5 GHz / ch 149` | `48:2f:6b:d1:a4:f2` (sabit) | Evet (1,2,4,8,12 m × 5) | **Hayır** (yalnız `%69–%81`) | **RED** | `signal_dbm` boş; yalnızca sinyal `%` var (`% -> dBm` dönüşümü yasak). |
| `RSSI_Measurements_Proje_Icin_Yapilan_Olcumler.csv` | Boş | `ch 6` (2.4 GHz) | `a2:ca:1e:fa:10:15` → `...:36` (bozuk!) | Evet (1,2,4,8,12 m × 5) | **Hayır** (yalnız `%79–%95`) | **RED** | `signal_dbm` boş; grup/cihaz eksik; Excel sürükleme (autofill) hatasıyla BSSID her satırda 1 artmış. |
| `measurement_table.csv` | Belirtilmemiş | Belirtilmemiş | Yalnız 1. satırda (`1e:b3:20:ce:82:a6`) | Evet (1,2,4,8,12 m × 5) | **Hayır** (yalnız `%83–%92`) | **RED** | Yalnız sinyal `%` var; bant/kanal, cihaz, grup ve 24 satırda BSSID eksik. |

---

## 2. Geçerli dBm Setlerinin `estimate_calibration.py` Fit Sonuçları

Resmî starter script (`scripts/estimate_calibration.py`) ile elde edilen doğrulanmış sonuçlar:

| İşlenmiş Dosya (`data/processed/`) | `unit_id` | Bant | Örnek ($N$) | Kestirilen $n$ | Eğim (dB/dec) | $A$ (dBm) | $R^2$ | 1 m Friis (dB) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `w02_valid_5ghz.csv` → `w02_5ghz_fit.json` | `W02_G01_5GHZ` | 5.0 GHz | 25 | **1.650886** | -16.508856 | -54.433198 | 0.892516 | 46.427183 |
| `w02_valid_2p4ghz.csv` → `w02_2p4ghz_fit.json` | `W02_U02_2P4GHZ` | 2.4 GHz | 25 | **1.978643** | -19.786425 | -50.901803 | 0.873591 | 40.052008 |

---

## 3. Karar Kuralı ve P09 İçin Önemli Çıkarım

1. **Ortak `class_calibration_v1` için yetersiz sayı:** Şartname v2 §4.1 gereği ortak sınıf kalibrasyonu için aynı bant/koşulda **en az 4 geçerli dBm ölçüm seti** gerekir. Bu pakette yalnızca **1 adet** geçerli `5 GHz dBm` seti (`W02_G01_5GHZ`, $n \approx 1.65$, koridor dalga kılavuzu etkisiyle $n < 2.0$) bulunmaktadır. Bu nedenle bu çıktılar `calibration/outputs/class_calibration_v1.json` yerine **konulmamış**, `data/processed/` altında denetim çıktısı olarak saklanmıştır.
2. **Hafta 3 (Lab 03) ve Resmi `class_calibration_v1` Durumu:** Şartnameye göre kalibrasyonun birincil kaynağı 3. hafta `L01–L06` LOS dBm ölçümleridir (ör. bizim `L03` Lab 03 PDF'inde 5 GHz `n = 2.63` bulunmuştu). Eğitmen ortak `class_calibration_v1.json` dosyasını yayımladığında (veya yeniden ölçüm kampanyası sonrası kesinleştirdiğinde) `calibration/outputs/class_calibration_v1.json` olarak eklenip P09 core koşuları onunla çalıştırılacaktır.
3. **P09 Açısından Değer:** Eldeki 2.4 GHz dBm seti (`n ≈ 1.98`) ile 5 GHz setlerinin (`W02_G01: n ≈ 1.65`, `L03 Lab 03: n ≈ 2.63`) farklı ortam/cihazlarda ciddi değişkenlik göstermesi, P09 raporundaki *"neden tek bir grubun veya tek bir bandın n değerini evrensel sabit kabul edemeyiz"* tartışması için doğrudan somut kanıt oluşturur.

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

---

## 4. 10.12.2026 Ek Denetim ve Kaynak Doğrulaması

Bu bölüm, ham CSV dosyalarının yeniden incelenmesi sonucunda elde edilen ek bulguları kaydeder. Orijinal CSV dosyaları değiştirilmemiştir.

### 4.1 Dosya bütünlüğü ve dBm sayımı

| Dosya | Satır | Geçerli dBm | Ek bulgu |
|---|---:|---:|---|
| `Week02_RSSI_Measurements_Template.csv` | 25 | 25 | Grup 1, 5 GHz / kanal 149 |
| `Week02_RSSI_Measurements_MuratDemirbas.csv` | 25 | 25 | 2.4 GHz; kanal 1 ve kanal 11 |
| `Week02_RSSI_Measurements_grup4.csv` | 25 | 0 | dBm alanları boş |
| `RSSI_Measurements_Proje_Icin_Yapilan_Olcumler.csv` | 25 | 0 | dBm alanları boş |
| `measurement_table.csv` | 25 | 0 | Farklı sütun yapısı; dBm ve mesafe alanları yok |

### 4.2 Grup 1 pilot ortalama doğrulaması

`Week02_RSSI_Measurements_Template.csv` dosyası üzerinde yapılan bağımsız hesaplama:

| Mesafe (m) | Tekrar | Hesaplanan ortalama (dBm) | Standart sapma (dB) |
|---:|---:|---:|---:|
| 1 | 5 | -55.60 | 3.71 |
| 2 | 5 | -57.60 | 2.30 |
| 4 | 5 | -64.80 | 1.30 |
| 8 | 5 | -69.00 | 1.00 |
| 12 | 5 | -72.80 | 1.79 |

Beş mesafenin ortalamaları `class_calibration_v1.json` dosyasındaki pilot ortalamalarıyla birebir eşleşmektedir.

### 4.3 Grup 1 kaynak metadata kontrolü

- Grup: `Grup 1`
- Cihaz: `Mac`
- BSSID: `5e:85:aa:bb:e3:a8`
- Bant / kanal: `5GHz/149`
- Mesafe ve tekrar düzeni: 5 mesafe × 5 tekrar

İncelenen dosyada cihaz, BSSID, grup ve bant/kanal alanları bütün satırlarda tutarlıdır. Notes alanı boştur.

### 4.4 Murat Demirbaş verisi için ek kanal ayrımı

Bağımsız ortalama hesaplamaları:

| Mesafe (m) | Kanal | Ortalama RSSI (dBm) |
|---:|---:|---:|
| 1 | 1 | -51.00 |
| 2 | 1 | -54.00 |
| 4 | 1 | -66.80 |
| 8 | 1 | -70.00 |
| 12 | 11 | -69.80 |

12 m ölçümünde kanal değiştiği için bu beş mesafe tek ve sabit kanallı bir ölçüm grubu olarak değerlendirilmemelidir.

### 4.5 Kalibrasyon ve kullanım sınırı

Bu ek denetim, Grup 1 pilot CSV verisinin yayımlanmış pilot ortalamalarıyla tutarlı olduğunu doğrular. Ancak tek başına sınıf kalibrasyonunu onaylamaz.

`calibration/class_calibration_v1.json` dosyasındaki P1, P2 ve P3 değerleri sınıf onayı beklemektedir. Pilot n değeri veya başka bir grubun n değeri bu parametrelerin yerine geçirilmemelidir.

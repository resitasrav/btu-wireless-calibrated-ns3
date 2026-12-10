# Hafta 3 Ölçüm Verisi Denetimi (Audit) — Eski Grup `L03`

Bu belge, ilk checkpoint gereksinimi (*"Audit edilmiş Week 2-3 measurement dosyası"*) kapsamında ekip üyelerinin eski laboratuvar grubu **L03**'e ait eldeki Week 3 tesliminin (`Resit_Asrav_23360859080_lab03.pdf`) teknik ve metodolojik denetimini özetler.

> **Önemli Kural:** Ortak sınıf kalibrasyonu (`class_calibration_v1`) eğitmen tarafından 6 eski laboratuvar grubunun (`L01–L06`) denetlenmiş ham ölçüm dosyalarından hesaplanacaktır. Bu belge L03 verimizin doğrulanabilirliğini ve tespit edilen eksiklerini kayıt altına alır; ham veri uydurulmamıştır ve tek başına `P1` yerine kullanılmaz.

---

## 1. Kaynak Metadata (`Resit_Asrav_23360859080_lab03.pdf`)

| Alan | Değer |
|---|---|
| Eski Laboratuvar Grubu | `L03` (Reşit Asrav, Esma Öztürk) |
| Teslim Sahibi | Reşit Asrav (`23360859080`) |
| Cihaz / İşletim Sistemi | Windows |
| SSID / BSSID | `BTU_Ogrenci` / `48:2f:6b:d1:a4:f2` |
| Bant / Kanal | `5 GHz` / Kanal `116` |
| Ölçüm Tarih / Saati | `29.09.2026 09:30` |

---

## 2. LOS Ölçüm Özeti ve Bağımsız OLS Doğrulaması

| Mesafe $d$ (m) | $\log_{10}(d)$ | Ortalama RSSI (dBm) | Std. Sapma (dB) | Ortalama SNR (dB) |
|---:|---:|---:|---:|---:|
| 1 | 0.0000 | -38.00 | 1.00 | 56.6 |
| 2 | 0.3010 | -44.30 | 1.53 | 50.3 |
| 4 | 0.6021 | -52.30 | 1.53 | 42.0 |
| 8 | 0.9031 | -60.60 | 1.53 | 34.0 |
| 12 | 1.0792 | -66.30 | 1.53 | 28.0 |

**Bağımsız Regresyon Doğrulaması (`RSSI(d) = A + m * log10(d)`, 5 mesafe ortalaması):**
- Eğim: `m = -26.2887 dB/decade` (PDF: `-26.3`)
- Yol kaybı üssü: `n = -m / 10 = 2.6289 ≈ 2.63` (PDF: `2.63` — **tutarlı**)
- 1 m kesim noktası: `A = -37.1295 dBm` (PDF: `-37.14 dBm` — **tutarlı**)
- 5 ortalama üzerinden $R^2 = 0.9954$ (PDF Şekil 1 etiketi `R² = 0.996` ile tutarlı; Tablo A'daki `0.9829` muhtemelen 15 ham örnek üzerinden hesaplanan $R^2$'dir).

---

## 3. Denetim Bulguları ve Eksikler

| # | Konu | Durum | Detay |
|---|---|---|---|
| 1 | **Ham satır-bazlı CSV dosyası** | **EKSİK** | Elde yalnız özet PDF var. `calibration/raw/measurement_template.csv` şemasına uygun ham CSV dosyasının eski L03 arşivinden bulunup `data/raw/` içine eklenmesi gerekiyor (Görev: Esma Öztürk). |
| 2 | **Bölüm B `human` satırı yazım hatası** | **HATA** | PDF Tablo B'de `65.4 dBm` (eksi işaretsiz) yazılmış; gerçek değer `-65.4 dBm` olmalıdır. |
| 3 | **Tablo A vs Şekil 1 $R^2$ farkı** | **NOT** | Tablo A (`0.9829`) ham örnekler, Şekil 1 (`0.996`) mesafe ortalamaları farkından kaynaklanıyor; raporda belirtilmelidir. |
| 4 | **Bölüm C `Spread` alanı** | **EKSİK** | Tablo altı boş bırakılmış (Bölüm E.4'te `9.33 dB` olarak verilmiş). |
| 5 | **Bölüm E.1 ifade hatası** | **NOT** | *"Mesafe arttıkça dBm değeri artmaktadır"* ifadesi ters yazılmış; mesafe arttıkça RSSI (dBm) azalır (daha negatif olur), path loss (dB) artar. |
| 6 | **Bölüm F kalite kontrol listesi** | **BOŞ** | 6 kontrol kutucuğu boş bırakılmış; ham CSV bulunduğunda tek BSSID (`48:2f:6b:d1:a4:f2`), sabit cihaz ve dBm birimi yeniden doğrulanmalıdır. |

---

## 4. Ham CSV Bulunduğunda Çalıştırılacak Doğrulama Komutu

```bash
python3 scripts/estimate_calibration.py data/raw/L03_los_measurements.csv \
  --band-ghz 5.0 \
  --output-json data/processed/L03_calibration_check.json \
  --summary-csv data/processed/L03_calibration_units.csv
```

---

## 5. Ek Arşiv Araştırması ve Teslim Karşılaştırması (10.12.2026)

L03 ham ölçüm dosyasını bulmak amacıyla Ubuntu kullanıcı dizini ve Windows tarafındaki `Downloads`, `Desktop`, `Documents` ve `OneDrive` klasörleri incelenmiştir.

### 5.1 Bulunan teslim belgeleri

| Dosya | İçerik | Değerlendirme |
|---|---|---|
| `Week03_Lab03_Submission_Form.ESMAOZTURK.pdf` | Madina Yusupova adına düzenlenmiş PDF | Karşılaştırma için incelendi |
| `Week03_Lab03_Submission_Form.ESMAOZTURK (1).pdf` | Esma Öztürk adına düzenlenmiş PDF | Karşılaştırma için incelendi |
| `Week03_Lab03_Submission_Form.ESMAOZTURK.docx` | Esma'nın Word teslimi | Metin, tablolar ve görseller incelendi |
| `Week03_Lab03_Submission_Form.ESMAOZTURK (1) (1).pdf` | PDF kopyası | SHA-256 ile diğer kopyayla aynı olduğu doğrulandı |

### 5.2 Teslimler arasındaki ortak sonuçlar

Esma ve Madina belgelerinde aşağıdaki özet sonuçlar aynıdır:

- LOS ortalamaları: `-38.00`, `-44.33`, `-52.33`, `-60.67`, `-66.33 dBm`
- Regresyon eğimi: yaklaşık `-26.33 dB/decade`
- Yol kaybı üssü: `n = 2.63`
- Regresyon: `R² = 0.9956`
- Engel kaybı: `14.33 dB`
- Cihaz yönelimi farkı: `9.33 dB`

Bu belgeler aynı özet sonuçları içerdiğinden bağımsız ölçüm grupları olarak değerlendirilemez. Aynı ölçüm kaynağından türemiş olabilecekleri ihtimali vardır; ancak kaynak ilişkisi doğrulanamamıştır.

### 5.3 Kaynak metadata farklılıkları

Bulunan teslimlerin metadata bilgileri, bu denetim belgesinin 1. bölümünde kayıtlı Reşit teslimiyle uyuşmamaktadır.

| Alan | Reşit teslimi (mevcut audit) | Esma / Madina teslimleri |
|---|---|---|
| SSID | `BTU_Ogrenci` | `Redmi Note 13 Pro 5G` |
| BSSID | `48:2f:6b:d1:a4:f2` | `96:2b:86:d0:e1:3a` |
| Bant | 5 GHz | 5 GHz |
| Kanal | 116 | 36 (80 MHz) |
| Ölçüm zamanı | 09:30 | 09:17–09:32 |
| Cihaz | Windows | Windows / MacBook Air |

Dolayısıyla özet RSSI değerlerinin eşleşmesi, bu teslimlerin Reşit'in orijinal ölçüm dosyası olduğunu kanıtlamaz. Farklı BSSID ve kanal bilgileri nedeniyle bu belgeler Reşit'in ham ölçüm kaynağının yerine kullanılamaz.

### 5.4 Word belgesi ve gömülü görseller

Esma'nın DOCX belgesinin metni, tabloları ve gömülü görselleri incelenmiştir.

- Belge içerisinde altı medya dosyası bulunmuştur.
- SHA-256 karşılaştırmasında bu dosyaların üç çift halinde birebir aynı olduğu doğrulanmıştır.
- Üç benzersiz görsel; LOS regresyon eğrisi, engel etkisi ve cihaz yönelimi grafikleridir.
- Grafikler ortalama değerleri ve hata çubuklarını göstermektedir.
- Görsellerde satır bazlı RSSI ölçüm kayıtları veya orijinal ölçüm ekran görüntüleri bulunmamaktadır.
- Word belgesi, PDF'deki özetlerden bağımsız yeni bir ham veri kaynağı sağlamamaktadır.

### 5.5 Sonuç ve veri kullanım kararı

| Kontrol | Sonuç |
|---|---|
| Reşit'e ait orijinal L03 ham CSV | Hâlâ bulunamadı |
| Esma PDF ve DOCX teslimleri | Bulundu, incelendi |
| Madina PDF teslimi | Bulundu, incelendi |
| Özet sonuçların eşleşmesi | Doğrulandı |
| Metadata eşleşmesi | Doğrulanmadı |
| Bağımsız ham ölçüm satırları | Bulunamadı |

**Veri kullanım kararı:** Esma ve Madina teslimleri karşılaştırma ve kaynak denetimi amacıyla saklanabilir. Ancak Reşit'in L03 ham CSV dosyası yerine kullanılamaz ve bağımsız ölçüm grupları olarak sayılamaz. Bu belgelerdeki özetler ortak sınıf kalibrasyonuna yeni bir ölçüm grubu olarak eklenmeyecektir.

Ham CSV bulunana kadar L03 için ham veri eksikliği açıkça raporlanacaktır. Eksik ölçümler yeniden oluşturulmayacak veya tahmin edilerek doldurulmayacaktır.

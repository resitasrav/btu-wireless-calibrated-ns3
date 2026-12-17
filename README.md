# P09 — Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz

**Bursa Teknik Üniversitesi — Kablosuz Ağlar Dönem Projesi (2026–2027)**
**Proje Kodu:** `P09` (PHY / Propagation • Seviye: Intermediate / Orta • Core Koşu: 40)
**Grup Üyeleri:** Reşit ASRAV (`23360859080`) ve Esma ÖZTÜRK (`23360859021`) — Eski Lab Grubu: `L03`

> **Gizlilik Kuralı:** Bu depo, ders notlandırması tamamlanana kadar private GitHub repository olarak tutulmalıdır. Ortak public starter repo (`https://github.com/ifs5/btu-wireless-calibrated-ns3`) yalnızca kaynak referansıdır. Projeye ait çözümler public depoya gönderilmemelidir.

---

## 1. Projenin Amacı ve Araştırma Sorusu

Bu projede ns-3.48 simülasyon ortamı kullanılarak 2.4 GHz ve 5 GHz Wi-Fi frekans bantlarının farklı mesafelerdeki performansı karşılaştırılmaktadır.

Çalışmanın temel araştırma sorusu şöyledir:

*Frequency-dependent 1 m reference loss ve measurement-informed distance exponent tutarlı ele alındığında 2.4 GHz ve 5.0 GHz aynı ağ koşulları altında throughput, PDR, gecikme ve kapsama trendi açısından nasıl karşılaştırılır?*

Karşılaştırmada frekansa bağlı 1 metre referans yol kaybı ve ölçüm verilerinden yararlanılarak belirlenen mesafe üssü dikkate alınmaktadır.

Projenin amacı yalnızca iki frekansın sonuçlarını karşılaştırmak değil, kullanılan yayılım modeli ve kalibrasyon varsayımlarının sonuçları nasıl etkilediğini de incelemektir.

## 2. Core Deney Matrisi

Deney senaryolarının temel kaynağı `projects/P09/matrix.json` dosyasıdır. Bu dosya proje deney planını tanımlar ve ekip kararı veya ders gereksinimi olmadan değiştirilmemelidir.

Ortak simülasyon motoru `ns3/btu-calibrated-wifi.cc` dosyasında bulunmaktadır. Projede ns-3.48 sürümü kullanılmaktadır.

### Sabit deney koşulları

| Parametre | Değer |
|---|---|
| Wi-Fi standardı | IEEE 802.11ax |
| Frekans bantları | 2.4 GHz ve 5.0 GHz |
| Kanal genişliği | 20 MHz |
| İstasyon sayısı | 10 |
| Topoloji | Ring |
| Erişim noktası | Merkezde |
| İletim gücü | 18 dBm |
| UDP yükü | 2 Mbps / STA |
| Paket boyutu | 1200 byte |
| Rate Manager | IdealWifiManager |
| Simülasyon süresi | 10 saniye |
| RNG seed | 20261005 |
| Run değerleri | 1, 2, 3, 4, 5 |

### Senaryo matrisi

| Scenario ID | Bant | Mesafe | Reference Loss | Model | Run |
|---|---:|---:|---:|---|---|
| `b2p4-d5-P0` | 2.4 GHz | 5 m | 40.052008 dB | P0-textbook, n=2.0 | 1–5 |
| `b2p4-d5-P1` | 2.4 GHz | 5 m | 40.052008 dB | P1-calibrated | 1–5 |
| `b2p4-d15-P0` | 2.4 GHz | 15 m | 40.052008 dB | P0-textbook, n=2.0 | 1–5 |
| `b2p4-d15-P1` | 2.4 GHz | 15 m | 40.052008 dB | P1-calibrated | 1–5 |
| `b5p0-d5-P0` | 5.0 GHz | 5 m | 46.427183 dB | P0-textbook, n=2.0 | 1–5 |
| `b5p0-d5-P1` | 5.0 GHz | 5 m | 46.427183 dB | P1-calibrated | 1–5 |
| `b5p0-d15-P0` | 5.0 GHz | 15 m | 46.427183 dB | P0-textbook, n=2.0 | 1–5 |
| `b5p0-d15-P1` | 5.0 GHz | 15 m | 46.427183 dB | P1-calibrated | 1–5 |

Core deney planı 8 senaryo ve her senaryo için 5 bağımsız çalıştırmadan oluşur. Toplam planlanan çalışma sayısı 40'tır.

### 1 metre Friis referans kaybı

| Frekans | Referans yol kaybı |
|---|---:|
| 2.4 GHz | 40.052008 dB |
| 5.0 GHz | 46.427183 dB |

Teorik referans kaybı farkı yaklaşık `6.375175 dB` değerindedir.

Bu değerler frekanslara göre başlangıç referans kaybını belirlemek için kullanılır.

## 3. Performans Ölçütleri

Simülasyon sonuçları dört temel ölçüt üzerinden incelenmektedir:

- **Throughput:** Birim zamanda başarıyla iletilen veri miktarı.
- **PDR (Packet Delivery Ratio):** Gönderilen paketlerin başarıyla ulaşan kısmının oranı.
- **Delay:** Paketlerin iletim sırasında yaşadığı gecikme.
- **Coverage Trend:** Mesafe arttıkça bağlantı performansının nasıl değiştiği.

Bu ölçütler farklı frekans ve yayılım modeli koşullarının karşılaştırılmasını sağlar.

## 4. Kritik Bilimsel Sınırlar ve Kalibrasyon

Projede kullanılan ölçüm verileri ve kalibrasyon değerleri değerlendirilirken verilerin hangi koşullarda elde edildiği dikkate alınmalıdır.

### Referans kaybı ve ölçüm verisi

- Week02 kesim noktası `A` (dBm), ns-3 içindeki `ReferenceLoss` (dB) ile aynı kavram değildir.
- Core akışta referans mesafesi 1 metre olarak ele alınır.
- `ReferenceLoss`, ilgili frekansın 1 metre Friis yol kaybı değeridir.
- Ölçüm verilerinden taşınan temel yayılım parametresi mesafe üssü `n` değeridir.

### Ortak mesafe üssü varsayımı

5 GHz ölçümlerinden elde edilen sınıf medyanı `n` değerinin 2.4 GHz senaryosunda kullanılması, ortak geometri altında kontrollü bir senaryo varsayımıdır.

Bu yaklaşım, 2.4 GHz bandının ayrıca ölçülerek kalibre edildiği anlamına gelmez. Sonuçlar yorumlanırken bu ayrım korunmalıdır.

### V1 ve V2 kalibrasyonlarının ayrımı

Depoda farklı aşamalarda hazırlanmış kalibrasyon dosyaları bulunmaktadır.

**V1:**
- `calibration/class_calibration_v1.json`
- `results/pilot_v1/`

İlk pilot çalışmasında kullanılan kalibrasyon yaklaşımı V1 dosyalarına dayanmaktadır. Bu çalışmanın sonuçları ayrı olarak arşivlenmiştir.

**V2:**
- `calibration/outputs/class_calibration_v2.json`
- `calibration/outputs/transfer_24_to_5ghz_v2.json`
- `calibration/APPROVED_CORE_CALIBRATION_v2.json`

V2 sınıf kalibrasyonu eğitim amaçlı kullanım kapsamındadır:

| Özellik | Değer |
|---|---|
| Durum | `APPROVED_FOR_TEACHING_ONLY` |
| Grup sayısı | 5 |
| Toplam örnek sayısı | 125 |
| Medyan mesafe üssü | 0.489060 |

V2 transfer dosyası da eğitim amaçlı bir varsayım içerir. Bu yaklaşım doğrudan ve kapsamlı 5 GHz saha ölçümüyle doğrulanmış bir fiziksel ortam kalibrasyonu olarak değerlendirilmemelidir.

`APPROVED_CORE_CALIBRATION_v2.json` dosyası bütünlük ve kullanım kapsamı kaydıdır. Tek başına fiziksel ortamın bilimsel olarak doğrulandığını göstermez.

**Önemli:** V1 ve V2 kalibrasyonları farklı çalışma aşamalarına aittir. Bu iki yaklaşımın sonuçları aynı deney setiymiş gibi birleştirilmemelidir.

## 5. Pilot Çalışma ve Sonuçların Arşivlenmesi

İlk pilot çalışma 12 Aralık 2026 tarihinde gerçekleştirilmiştir.

Bu pilot çalışmada kullanılan mesafe üssü:

`n = 1.65088555`

Pilot çalışma 8 senaryo ve her senaryo için 5 tekrar olacak şekilde toplam 40 çalıştırmadan oluşmaktadır.

Pilot sonuçlarının bulunduğu klasör:

`results/pilot_v1/`

Bu klasörde ham simülasyon verileri, özet CSV dosyaları ve grafikler bulunmaktadır.

Pilot çalışma kapsamında oluşturulan grafikler:

- Throughput karşılaştırması
- PDR karşılaştırması
- Delay karşılaştırması
- Coverage değerlendirmesi
- Bant ve mesafe eğilimleri

Pilot sonuçları ilk çalışma aşamasına aittir. V1 pilot sonuçları, V2 kalibrasyonuyla elde edilmiş yeni sonuçlar gibi sunulmamalıdır.

## 6. Depo Düzeni

Projenin temel dosya ve klasör yapısı aşağıdaki gibidir:

```text
btu-wireless-calibrated-ns3/
│
├── analysis/
│   ├── README.md
│   ├── plot_p09_pilot_v1.py
│   └── verify_p09_pipeline.py
│
├── calibration/
│   ├── APPROVED_CORE_CALIBRATION_v2.json
│   ├── class_calibration_v1.json
│   ├── example/
│   ├── outputs/
│   │   ├── calibrated-channel.json
│   │   ├── calibration-units.csv
│   │   ├── class_calibration_v2.json
│   │   └── transfer_24_to_5ghz_v2.json
│   └── raw/
│
├── code/
│   └── run_p09.py
│
├── config/
│   └── p09_project_card.md
│
├── data/
│   ├── processed/
│   └── raw/
│       ├── L03_lab03_audit.md
│       └── w02/
│
├── docs/
│   ├── ADVANCED_STARTERS.md
│   ├── AI_POLICY.md
│   ├── P09_CHECKLIST.md
│   ├── P09_ENVIRONMENT_SETUP.md
│   ├── P09_WORK_PLAN.md
│   ├── PROJECT_CATALOG.md
│   ├── PROJECT_SPEC.md
│   ├── REPO_KULLANIMI.md
│   ├── REPRODUCIBILITY.md
│   └── ...
│
├── environment/
│   ├── SETUP.md
│   └── ns3-version.txt
│
├── ns3/
│   └── btu-calibrated-wifi.cc
│
├── projects/
│   └── P09/
│       ├── README.md
│       └── matrix.json
│
├── results/
│   ├── pilot_v1/
│   │   ├── figures/
│   │   ├── raw/
│   │   ├── summary/
│   │   └── README.md
│   └── summary/
│
├── scripts/
│   ├── aggregate_results.py
│   ├── estimate_calibration.py
│   ├── p09_band_analysis.py
│   ├── plot_p09_analysis.py
│   ├── run_matrix.py
│   ├── student_pilot.py
│   └── validate_results.py
│
├── tests/
│
├── upstream/
│   └── starter-version.txt
│
├── AI_USAGE.md
├── CONTRIBUTING.md
├── GOREVLENDIRMELER.md
├── LICENSE
└── README.md
```

## 7. Geliştirme ve Analiz Çalışmaları

Proje sürecinde simülasyon ortamı, ölçüm verileri, kalibrasyon, analiz ve doğrulama aşamalarında ekip çalışması yürütülmüştür.

### Esma Öztürk

- Week02 ölçüm verilerinin incelenmesi ve denetlenmesi.
- L03 laboratuvar ölçüm denetiminin yapılması.
- Kalibrasyon yönteminin ve kullanım sınırlarının değerlendirilmesi.
- Simülasyon çalıştırıcısında güvenlik ve parametre doğrulama kontrolleri.
- `code/run_p09.py` ve `scripts/run_matrix.py` üzerinde geliştirmeler.
- `scripts/p09_band_analysis.py` ile bant karşılaştırma analizleri.
- `scripts/plot_p09_analysis.py` ile grafik çalışmalarının hazırlanması.
- Pilot çalışma ve analiz süreçlerine yönelik testlerin geliştirilmesi.
- Dokümantasyon ve yapay zekâ kullanım açıklamalarının düzenlenmesi.
- Teknik raporun hazırlanması.
### Reşit Asrav

- Ubuntu ve ns-3.48 geliştirme ortamının hazırlanması.
- Pilot simülasyon çalışmalarının yürütülmesi.
- Simülasyon ham verilerinin ve özet sonuçlarının oluşturulması.
- Pilot çalışma grafiklerinin hazırlanması.
- Simülasyon ve analiz iş akışına yönelik geliştirmeler.
- Sonuçların kontrol edilmesi ve proje dosyalarına aktarılması.

Çalışmalar proje sürecinde ekip üyelerinin katkılarıyla birlikte yürütülmüştür.

## 8. Tekrar Üretilebilirlik ve Kontroller

Projede deneylerin ve analizlerin kontrol edilebilmesi için çeşitli betikler ve test dosyaları hazırlanmıştır.

Öne çıkan dosyalar:

- `analysis/verify_p09_pipeline.py`
- `scripts/validate_results.py`
- `scripts/aggregate_results.py`
- `scripts/run_matrix.py`
- `tests/`

P09 deney planında sabit RNG seed değeri `20261005` olarak belirlenmiştir. Core deney matrisi 8 senaryo ve 5 bağımsız tekrar içerir.

Sonuç dosyalarının üzerine kontrolsüz biçimde yazılmamalıdır. Yeni deney çıktıları için ayrı dosya adları kullanılmalı ve ham sonuçlar elle değiştirilmemelidir.

**Kalibrasyon uyarısı:** `code/run_p09.py` dosyasının varsayılan kalibrasyon yolu V1 dosyasına işaret etmektedir. Bu nedenle çalıştırma öncesinde kullanılacak kalibrasyon dosyasının ve doğrulama koşullarının güncel proje gereksinimleriyle uyumlu olduğu kontrol edilmelidir. Eski V1 komutları doğrudan V2 çalıştırma talimatı olarak kullanılmamalıdır.

Ortam kurulumu ve tekrar üretilebilirlik bilgileri için `environment/SETUP.md`, `docs/P09_ENVIRONMENT_SETUP.md` ve `docs/REPRODUCIBILITY.md` dosyaları incelenebilir.

## 9. Kullanılan Teknolojiler

- **ns-3.48:** Kablosuz ağ simülasyon ortamı.
- **C++:** ns-3 simülasyon kodları.
- **Python 3:** Deney çalıştırma, veri işleme ve analiz.
- **Ubuntu 24.04:** Geliştirme ve simülasyon ortamı.
- **CMake:** Derleme ve proje yapılandırması.
- **Git ve GitHub:** Sürüm kontrolü ve ekip çalışması.

## 10. Test ve Doğrulama

Proje kapsamında simülasyon çalıştırıcısı, deney matrisi, kalibrasyon kontrolleri ve analiz betikleri için test dosyaları hazırlanmıştır.

Testler `tests/` klasöründe tutulmaktadır. Bu testler, farklı proje bileşenlerinin beklenen şekilde çalışmasını ve güvenlik kontrollerinin korunmasını amaçlamaktadır.

Sonuçların veri yapısına uygunluğunu kontrol etmek ve analiz sürecini doğrulamak için doğrulama betikleri de geliştirilmiştir.

## 11. İlgili Proje Belgeleri

Projenin farklı aşamalarına ait ayrıntılar aşağıdaki dosyalarda bulunmaktadır:

- Ekip iş planı ve görev dağılımı: [`docs/P09_WORK_PLAN.md`](docs/P09_WORK_PLAN.md)
- Takip ve milestone listesi: [`docs/P09_CHECKLIST.md`](docs/P09_CHECKLIST.md)
- WSL2 / Ubuntu ns-3.48 kurulum rehberi: [`docs/P09_ENVIRONMENT_SETUP.md`](docs/P09_ENVIRONMENT_SETUP.md)
- L03 ölçüm denetimi: [`data/raw/L03_lab03_audit.md`](data/raw/L03_lab03_audit.md)
- Week02 sınıf ölçüm denetimi: [`data/raw/week02_class_audit.md`](data/raw/week02_class_audit.md)
- AI kullanım kaydı: [`AI_USAGE.md`](AI_USAGE.md)
- Dersin depo kullanım kılavuzu: [`docs/REPO_KULLANIMI.md`](docs/REPO_KULLANIMI.md)
- Proje gereksinimleri: [`docs/PROJECT_SPEC.md`](docs/PROJECT_SPEC.md)
- AI kullanım politikası: [`docs/AI_POLICY.md`](docs/AI_POLICY.md)
- Tekrar üretilebilirlik: [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md)
- Pilot çalışma açıklaması: [`results/pilot_v1/README.md`](results/pilot_v1/README.md)
- P09 deney matrisi: [`projects/P09/matrix.json`](projects/P09/matrix.json)

## 12. Sonuç

Bu proje kapsamında 2.4 GHz ve 5 GHz Wi-Fi bantlarının performansını karşılaştırmak için ns-3.48 üzerinde bir simülasyon ve analiz çalışması hazırlanmıştır.

Throughput, PDR, delay ve kapsama eğilimi gibi ölçütler değerlendirmeye alınmıştır. Frekansa bağlı 1 metre referans yol kaybı ve ölçüm verilerinden elde edilen kalibrasyon yaklaşımı da çalışmanın temel parçalarını oluşturmuştur.

Sonuçlar yorumlanırken kullanılan kalibrasyon verilerinin kapsamı, deney koşulları ve bilimsel sınırlamaları dikkate alınmalıdır. Çalışma, gerçek fiziksel ortamın tüm özelliklerini kesin olarak temsil eden bir saha testi değil, ölçüm verilerinden yararlanan bir ders projesi ve simülasyon karşılaştırmasıdır.

---

**Bursa Teknik Üniversitesi — Kablosuz Ağlar Dersi**
**2026–2027 Güz Dönemi**

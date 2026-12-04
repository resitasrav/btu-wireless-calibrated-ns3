# Final Teknik Rapor Taslağı — P09: Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz

> **Hedef Uzunluk:** 6–8 sayfa (ekler hariç) • **Şartname Referansı:** v1.0 §9.1 & v2.0 §10  
> **Yazarlar:** Reşit ASRAV (`23360859080`), Esma ÖZTÜRK (`23360859021`)  
> **Not:** `[SİMÜLASYON SONRASI DOLDURULACAK]` bölümleri yalnızca doğrulanmış gerçek `ns-3.48` çıktıları (`results/raw/P09_raw.csv`, `results/summary/P09_summary.csv`) ile doldurulacaktır.

---

## Özet (Abstract)
- Amaç: 2.4 GHz ve 5.0 GHz bantlarının aynı ağ ve trafik koşullarında, bant başına fiziksel olarak tutarlı 1 m Friis referans kaybı ve ölçüm-temelli yol kaybı üssü (`n`) ile `ns-3.48` üzerinde nicel karşılaştırılması.
- Temel bulgular: `[SİMÜLASYON SONRASI DOLDURULACAK — P0 vs P1 ve 5 m vs 15 m temel sayısal sonuçlar (%95 GA ile)]`.

## 1. Problem ve Motivasyon
- 2.4 GHz ve 5.0 GHz bantları arasındaki kapsama (düşük frekansta daha düşük serbest uzay kaybı) ile spektrum/parazit koşulları ödünleşimi.
- İdeal serbest uzay (`n = 2.0`) varsayımı ile ölçüm-kalibrasyonlu iç mekân modeli (`P1`) arasındaki farkın ağ performansına etkisi.

## 2. Araştırma Sorusu ve Hipotezler
- **Araştırma Sorusu:** Frequency-dependent 1 m reference loss ve measurement-informed distance exponent tutarlı ele alındığında 2.4 GHz ve 5.0 GHz aynı ağ koşulları altında throughput, PDR, gecikme ve kapsama trendi açısından nasıl farklılaşır?
- **Öngörüler (Simülasyon Öncesi):**
  - **H1 (1 m Friis Farkı):** 5.0 GHz (`46.43 dB`) ile 2.4 GHz (`40.05 dB`) arasındaki `+6.38 dB` 1 m referans kaybı farkı, özellikle `15 m` ve `P1` altında 5.0 GHz'de daha düşük alınan güç ve olası MCS düşüşüne yol açacaktır.
  - **H2 (P0 vs P1):** `n_median > 2.0` ise `P1-calibrated` modeli `15 m`'de ek sönümleme üreterek textbook (`P0`) modelinin iyimserliğini gösterecektir.
  - **H3 (5 m Yüksek SNR):** `5 m`'de her iki bant da yüksek SNR bölgesinde kalacağından fark `15 m`'ye göre daha dar olacaktır.

## 3. Ölçüm ve Kalibrasyon Yöntemi
- Eski `L03` ölçüm kaynağı ve denetim özeti (`data/raw/L03_lab03_audit.md` — 5 GHz Kanal 116, `BTU_Ogrenci`, `n ≈ 2.63`).
- Ortak sınıf kalibrasyonu (`class_calibration_v1`): `[EĞİTMEN DUYURUSU SONRASI DOLDURULACAK]`.
- $L_{\text{Friis}}(1\text{ m}, f) = 20 \log_{10}(4\pi f / c)$: `2.4 GHz -> 40.052008 dB`, `5.0 GHz -> 46.427183 dB`.
- `A` (dBm) ≠ `ReferenceLoss` (dB) kuralı ve **P09 özel varsayımı** (5 GHz sınıf `n` değerinin 2.4 GHz'de kullanımı yalnızca kontrollü senaryo varsayımıdır; bağımsız 2.4 GHz kalibrasyonu değildir).

## 4. Simülasyon Kurulumu ve Deney Matrisi
- `ns-3.48`, `ns3/btu-calibrated-wifi.cc`, `YansWifiChannel`, `LogDistancePropagationLossModel`, `IdealWifiManager`.
- `projects/P09/matrix.json`: `802.11ax`, `20 MHz`, `nSta=10`, `ring`, `18 dBm`, `2 Mbps/STA UDP`, `1200 B`, `10 s`, `seed=20261005`, `runs=1..5` (40 core koşu).
- İstatistiksel özet: $N=5$ tekrar için ortalama, SD ve `%95` GA.

## 5. Sonuçlar (Results)
- `[SİMÜLASYON SONRASI DOLDURULACAK — results/summary/P09_summary.csv özet tablosu]`
- `figures/fig1_throughput_band_distance.png`
- `figures/fig2_pdr_band_distance.png`
- `figures/fig3_delay_band_distance.png`
- `figures/fig4_p09_dashboard_coverage.png`

## 6. Tartışma ve Sınırlılıklar
- Fiziksel mekanizma (Friis + `n` → alınan güç → MCS seçimi → throughput/PDR/gecikme).
- Sınırlılıklar: 5 GHz'den taşınan ortak `n` varsayımı; tek-BSS izole kanal (gerçekte 2.4 GHz'de yoğun komşu parazit ve yalnızca 3 örtüşmeyen 20 MHz kanal); sabit `20 MHz` kanal genişliği; shadowing/duvar eksikliği; sabit hızlı UDP trafik.

## 7. Sonuç
- `[SİMÜLASYON SONRASI DOLDURULACAK]`

## 8. Kaynakça
- Doğrulanmış resmi `ns-3.48` dokümantasyonu ve IEEE 802.11ax kaynakları (yalnız gerçekten incelenen kaynaklar).

## 9. Reproducibility ve AI Kullanım Beyanı
- `upstream/starter-version.txt`, `ns-3.48`, `class_calibration_v1` hash'i, çalıştırma/grafik komutları ve `AI_USAGE.md` özeti.

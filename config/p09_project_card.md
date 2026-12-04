# P09 Proje Kartı — 2.4 GHz vs 5 GHz

Bu özet, ders şartnamesi (`v1.0` & `v2.0`), proje matrisi (`v2`) ve `projects/P09/README.md` gereksinimlerini tek yerde toplar.

## Temel Bilgiler
- **Proje Kodu:** `P09`
- **Başlık:** Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz (*2.4 ve 5 GHz aynı koşulda nasıl karşılaştırılır?*)
- **Aile / Seviye:** PHY / Propagation • Intermediate (Orta)
- **Starter:** Ortak starter (`ns3/btu-calibrated-wifi.cc`)
- **Core Koşu Bütçesi:** `40` koşu (`8` senaryo × `5` tekrar)
- **Ortak Modeller:** `P0-textbook` (`n = 2.0`) ve `P1-calibrated` (`n = class median`)

## Araştırma Sorusu
- Frequency-dependent 1 m reference loss ve measurement-informed distance exponent tutarlı ele alındığında 2.4 ve 5 GHz aynı ağ koşullarında nasıl karşılaştırılır?

## Deney Tasarımı (`projects/P09/matrix.json` — Frozen)
- **Değiştirilen Faktörler:**
  - `bandGHz`: `2.4`, `5.0`
  - `distanceM`: `5`, `15` m
  - `modelLabel` / `pathLossExponent`: `P0-textbook` (`2.0`), `P1-calibrated` (`$N_MEDIAN`)
  - `referenceLossDb`: Bant başına 1 m Friis kaybı (`2.4 GHz: 40.052008 dB`, `5.0 GHz: 46.427183 dB`)
- **Sabit Parametreler:** `standard=ax`, `channelWidthMHz=20`, `nSta=10`, `topology=ring`, `apPlacement=center`, `txPowerDbm=18`, `offeredLoadMbpsPerSta=2`, `packetSize=1200`, `rateManager=ideal`, `simulationTimeS=10`, `seed=20261005`, `runs=[1,2,3,4,5]`.

## Zorunlu Metrikler ve Grafikler
- `aggregate_throughput_mbps`, `pdr_pct`, `mean_delay_ms`, `jain_fairness`, `5 m -> 15 m` kapsama trendi (`mean`, `sd`, `%95 GA`).

## Bilimsel Sınırlar
1. Week 3 kesim noktası `A` (dBm) ≠ ns-3 `ReferenceLoss` (dB); `ReferenceLoss` 1 m Friis kaybıdır.
2. 5 GHz sınıf `n` değerinin 2.4 GHz'de kullanımı yalnızca **kontrollü senaryo varsayımıdır**; *"2.4 GHz ölçümle kalibre edildi"* denemez.
3. Gerçek iç mekânda 2.4 GHz komşu BSS paraziti ve kanal çakışması izole tek-BSS modelde yer almaz; Discussion/Limitations bölümünde tartışılmalıdır.

## Opsiyonel İleri Uzantı (+0…5 Puan)
- Yalnız 40 core koşu tamamen doğrulanıp tekrarlanabilir olduktan sonra: kontrollü bir **2.4 GHz LOS ölçüm seti** toplayıp `scripts/estimate_calibration.py --band-ghz 2.4` ile ayrı `n_2_4` fit etmek ve ayrı etiketli exploratory/extension çıktısında karşılaştırmak.

# P09 — Ölçüm-Temelli Propagation ile 2.4 GHz vs 5 GHz

**Aile:** PHY / Propagation  
**Zorluk seviyesi:** Intermediate  
**Core run bütçesi:** 40 run (8 senaryo × 5 tekrar)

## Araştırma sorusu

Frequency-dependent 1 m reference loss ve measurement-informed distance exponent tutarlı ele alındığında 2.4 ve 5 GHz nasıl karşılaştırılır?

## Birincil factor

`bandGHz`: 2.4, 5.0

## Zorunlu metric'ler

throughput; PDR; delay; coverage trend

## Ortak zorunluluk

En az **P0 textbook propagation** (`n=2.0`) ile **P1 class-calibrated propagation** (`n=median`) karşılaştırılmalıdır. P1 değeri yalnızca resmî olarak onaylanmış sınıf kalibrasyonundan alınmalıdır. Frozen seed/run politikası kullanılmalı ve raw CSV sonuçları korunmalıdır.

P1 deneyleri için `calibration/outputs/class_calibration_v1.json` dosyası kullanılmalıdır. Dosyada `calibration_status` değeri `approved` olmalı, en az 4 farklı geçerli ölçüm grubu bulunmalı ve `p0_n` ile `p1_n` değerleri geçerli olmalıdır. Pilot veya sentetik kalibrasyon verileri gerçek deneylerde kullanılmamalıdır. Resmî kalibrasyon yayımlanmadan gerçek deneyler başlatılmamalıdır.

## Deney tekrarı ve seed politikası

Sabit seed değeri `20261005` olarak kullanılacaktır. Her senaryo 5 bağımsız run ile çalıştırılacaktır. Toplam core deney bütçesi 8 senaryo × 5 tekrar = 40 run olacaktır. Ham CSV sonuçları korunmalı ve mevcut sonuç dosyalarının üzerine yazılmamalıdır.

## Starter

`common` starter (`ns3/btu-calibrated-wifi.cc`)

## Optional +0…5 extension

Temel 40 koşu tamamlanıp sonuçlar doğrulandıktan sonra isteğe bağlı olarak kontrollü bir 2.4-GHz reference dataset toplanıp fit edilebilir. 5-GHz exponent değerinin 2.4 GHz için kullanılması ayrı bir 2.4-GHz kalibrasyonu değil, kontrollü bir ortak geometri varsayımıdır.

## Sınıf ortak araştırmasına katkısı

Cross-band calibration metodolojisi.

Core experiment matrix için `matrix.json` dosyasını kullanın. Core matrix üzerinde onaysız değişiklik yapmayın.

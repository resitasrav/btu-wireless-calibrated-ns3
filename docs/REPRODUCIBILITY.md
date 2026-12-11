# Reproducibility Kuralları

Bu belge, P09 deneylerinin aynı koşullarda yeniden çalıştırılabilmesi ve sonuçların doğrulanabilmesi için uygulanacak kuralları açıklar.

## 1. Yazılım ve ortam sürümü

- Course repository'de belirtilen frozen ns-3 sürümü kullanılmalıdır. P09 için hedef sürüm **ns-3.48**'dir.
- Kullanılan işletim sistemi, derleyici, Python ve ns-3 sürümü final raporda belirtilmelidir.
- Starter commit SHA bilgisi `upstream/starter-version.txt` dosyasında korunmalıdır.

## 2. Ham verilerin korunması

- Raw measurement ve raw simulation CSV dosyaları korunmalıdır.
- Ham ölçüm veya simülasyon sonuçları sonradan elle değiştirilmemelidir.
- Hatalı veya eksik deneyler silinmemeli; durumları ayrı ve açıklamalı şekilde kaydedilmelidir.
- Mevcut sonuç CSV dosyasının üzerine yazılmamalıdır. Yeni deneyler için ayrı çıktı dosyası kullanılmalıdır.

## 3. Sınıf kalibrasyonu

- Gerçek P09 deneylerinde yalnızca eğitmen tarafından yayımlanmış ve onaylanmış sınıf kalibrasyonu kullanılmalıdır.
- Kalibrasyon dosyasında `calibration_status` değeri `approved` olmalıdır.
- `valid_groups` listesinde en az `minimum_comparable_groups` kadar geçerli ve farklı grup bulunmalıdır. P09 için beklenen asgari sayı 4'tür.
- P0 için `p0_n`, P1 için `p1_n` kullanılmalıdır.
- Eksik, geçersiz veya onaylanmamış kalibrasyonla gerçek deney başlatılmamalıdır.
- Pilot ölçümler, sentetik örnekler veya grupların kendi hesapladığı değerler resmî sınıf kalibrasyonu yerine kullanılmamalıdır.
- Kalibrasyon parametreleri daha iyi sonuç elde etmek amacıyla sessizce değiştirilmemelidir.

## 4. Kalibrasyon dosyası yolları

Kullanılan çalıştırıcıya göre varsayılan dosya yolu farklıdır:

- `scripts/run_matrix.py`: `calibration/class_calibration_v1.json`
- `code/run_p09.py`: `calibration/outputs/class_calibration_v1.json`

Komut satırında `--calibration` parametresi verilirse belirtilen dosya kullanılır. Çalıştırmadan önce seçilen dosyanın resmî ve onaylı sürüm olduğu doğrulanmalıdır.

## 5. Seed ve tekrar politikası

- P09 için sabit RNG seed değeri `20261005` olarak belirlenmiştir.
- Seed değeri gerektiğinde `--seed` parametresiyle açıkça verilebilir.
- Core matrix aksi belirtilmedikçe beş bağımsız ns-3 run numarası kullanır.
- P09 core deney planı 8 senaryo ve 5 tekrar olmak üzere toplam 40 koşudan oluşur.
- Seed ve run numarası sonuç CSV dosyasında saklanmalıdır.
- Farklı run numaraları bağımsız tekrarları temsil eder; seed ve run birbirinin yerine kullanılmamalıdır.

## 6. Deney sonuçlarının değerlendirilmesi

- Sonucu uygun olmadığı için bir run silinmez.
- Gerçek simülasyon hataları ayrı ve belgeli olarak işaretlenir.
- Eksik veya geçersiz sonuçlar doğrulama aşamasında belirlenmelidir.
- Raw sonuçlar ile özet istatistikler birbirinden ayrı tutulmalıdır.

## 7. Sonuçların yeniden üretimi

Her final figürünün yeniden üretilebilmesi için aşağıdaki bilgiler korunmalıdır:

- Kullanılan kod ve Git commit bilgisi.
- Proje ve senaryo kimliği.
- Experiment matrix ve yapılandırma dosyaları.
- Propagation model etiketi.
- Seed ve run numarası.
- Raw sonuç CSV dosyaları.
- Analiz ve grafik üretim komutları.

## 8. Core ve exploratory deneylerin ayrılması

- Exploratory ve bonus deneyler frozen core dataset ile etiketsiz biçimde karıştırılmamalıdır.
- P09'un opsiyonel 2.4 GHz uzantısı, 40 core koşusu tamamlanıp doğrulanmadan yürütülmemelidir.
- Uzantı deneylerinin sonuçları ayrı dosya ve etiketlerle saklanmalıdır.

## 9. Yayın amaçlı tekrar deneyleri

Ders sonrasında publication-quality rerun yapılırsa frozen experiment manifest kullanılmalı ve sonuçlar ayrı bir çıktı dizinine kaydedilmelidir.

## 10. Son teslimde saklanacak bilgiler

Final tesliminde kullanılan yazılım sürümleri, commit hash, proje ve senaryo kimlikleri, kalibrasyon dosyası ve sürümü, seed/run politikası, sonuç CSV dosyaları ve figürleri üreten komutlar açıkça belirtilmelidir.

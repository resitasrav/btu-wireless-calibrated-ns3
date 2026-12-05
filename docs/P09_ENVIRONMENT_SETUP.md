# P09 Ortam Kurulum ve ns-3.48 Çalıştırma Rehberi

Hedef simülatör **ns-3.48** olup dersin desteklediği ortam **Linux / Ubuntu 24.04**'tür.

> **Mevcut Linux Makine Durumu (Doğrulandı):**
> - `ns-3.48` kurulu dizin: `~/ns3/ns-3.48`
> - `code/run_p09.py` aracı `--ns3-root` verilmediğinde `$NS3_ROOT` ortam değişkenini, ardından `~/ns3/ns-3.48` dizinini **otomatik bulur**.
> - Sistem `python3` (3.12.3) üzerinde `matplotlib`, `pandas` ve `numpy` halihazırda kuruludur; ek `venv` açmadan doğrudan çalıştırılabilir.

---

## 1. Sıfırdan Kurulum (Yeni Makine / Takım Arkadaşı İçin)

### Windows Üzerinde WSL2 Ubuntu (İsteğe Bağlı)

Windows PowerShell'i **Yönetici olarak** açıp:

```powershell
wsl --install -d Ubuntu-24.04
```

### Ubuntu İçinde `ns-3.48` Bağımlılıkları ve Build

> **Önemli:** `ns-3.48` kaynak ağacını bu git reposunun **dışında** (ör. `~/ns3/ns-3.48`) tutun; git'e commit edilmez.

```bash
sudo apt update
sudo apt install -y g++ python3 python3-pip python3-venv cmake ninja-build git ccache wget tar bzip2

mkdir -p ~/ns3 && cd ~/ns3
wget https://www.nsnam.org/releases/ns-allinone-3.48.tar.bz2
tar xjf ns-allinone-3.48.tar.bz2
mv ns-allinone-3.48/ns-3.48 ~/ns3/ns-3.48
cd ~/ns3/ns-3.48

./ns3 configure --build-profile=optimized --enable-examples
./ns3 build
```

---

## 2. P09 Deneylerini Çalıştırma (Ubuntu / Linux)

Repo dizinine girin:

```bash
cd ~/Desktop/kablosuz-aglar/btu-wireless-calibrated-ns3
```

*(Farklı bir dizinde `ns-3.48` kullanıyorsanız `export NS3_ROOT=/yol/ns-3.48` ayarlayabilir veya her komuta `--ns3-root /yol/ns-3.48` verebilirsiniz.)*

### Adım A — Bütünlük ve Dry-Run

```bash
python3 analysis/verify_p09_pipeline.py
python3 code/run_p09.py --dry-run
```

### Adım B — Hafta 7 Baseline Checkpoint (P0 vs P1)

Resmî `calibration/outputs/class_calibration_v1.json` eklendikten sonra:

```bash
python3 code/run_p09.py \
  --calibration calibration/outputs/class_calibration_v1.json \
  --scenarios b5p0-d5-P0,b5p0-d5-P1 \
  --runs 1 \
  --output results/raw/P09_baseline_checkpoint.csv

python3 scripts/validate_results.py results/raw/P09_baseline_checkpoint.csv
```

### Adım C — Tüm 40 Core Koşusu, Doğrulama, Özet ve Grafik Üretimi

```bash
python3 code/run_p09.py \
  --calibration calibration/outputs/class_calibration_v1.json \
  --output results/raw/P09_raw.csv

python3 scripts/validate_results.py results/raw/P09_raw.csv

python3 scripts/aggregate_results.py results/raw/P09_raw.csv \
  --output results/summary/P09_summary.csv

python3 analysis/plot_p09_results.py \
  --summary results/summary/P09_summary.csv \
  --out-dir figures
```

> **Not:** GitHub repo ayarlarından deponun **Private** olduğundan ve Esma Öztürk'ün collaborator olarak eklendiğinden emin olun.

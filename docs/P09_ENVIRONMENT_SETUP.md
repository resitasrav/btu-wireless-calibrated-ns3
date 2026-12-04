# P09 Ortam Kurulum ve ns-3.48 Çalıştırma Rehberi

Hedef simülatör **ns-3.48** olup dersin desteklediği ortam **Linux / Ubuntu**'dur. Windows üzerinde en temiz kurulum **WSL2 (Ubuntu 24.04)** veya bir **Ubuntu 24.04 VM** ile yapılır.

---

## 1. Windows Üzerinde WSL2 Ubuntu Kurulumu

Windows PowerShell'i **Yönetici olarak** açıp:

```powershell
wsl --install -d Ubuntu-24.04
```

Yeniden başlatma sonrası Ubuntu terminalini açıp kullanıcı/parola oluşturun.

---

## 2. Ubuntu İçinde ns-3.48 Bağımlılıkları ve Build

> **Önemli:** `ns-3.48` kaynak ağacını bu git reposunun **dışında** (ör. `~/ns3-workspace/ns-allinone-3.48/ns-3.48`) tutun; git'e commit edilmez.

```bash
sudo apt update
sudo apt install -y g++ python3 python3-pip python3-venv cmake ninja-build git ccache wget tar bzip2

mkdir -p ~/ns3-workspace && cd ~/ns3-workspace
wget https://www.nsnam.org/releases/ns-allinone-3.48.tar.bz2
tar xjf ns-allinone-3.48.tar.bz2
cd ns-allinone-3.48/ns-3.48

./ns3 configure --build-profile=optimized --enable-examples
./ns3 build
./ns3 run examples/wireless/wifi-simple-infra
```

---

## 3. P09 Deneylerini Çalıştırma

WSL içinde repoyu Linux dosya sistemine klonlayın (veya `/mnt/c/...` yolundan erişin):

```bash
cd ~/ns3-workspace
git clone https://github.com/resitasrav/btu-wireless-calibrated-ns3.git
cd btu-wireless-calibrated-ns3

python3 -m venv .venv
source .venv/bin/activate
pip install matplotlib numpy pandas
```

### Adım A — Bütünlük ve Dry-Run

```bash
python3 analysis/verify_p09_pipeline.py
python3 code/run_p09.py \
  --ns3-root ~/ns3-workspace/ns-allinone-3.48/ns-3.48 \
  --dry-run
```

### Adım B — Hafta 7 Baseline Checkpoint (P0 vs P1)

```bash
python3 code/run_p09.py \
  --ns3-root ~/ns3-workspace/ns-allinone-3.48/ns-3.48 \
  --calibration calibration/outputs/class_calibration_v1.json \
  --scenarios b5p0-d5-P0,b5p0-d5-P1 \
  --runs 1 \
  --output results/raw/P09_baseline_checkpoint.csv

python3 scripts/validate_results.py results/raw/P09_baseline_checkpoint.csv
```

### Adım C — Tüm 40 Core Koşusu, Doğrulama, Özet ve Grafikler

```bash
python3 code/run_p09.py \
  --ns3-root ~/ns3-workspace/ns-allinone-3.48/ns-3.48 \
  --calibration calibration/outputs/class_calibration_v1.json \
  --output results/raw/P09_raw.csv

python3 scripts/validate_results.py results/raw/P09_raw.csv

python3 scripts/aggregate_results.py results/raw/P09_raw.csv \
  --output results/summary/P09_summary.csv

python3 analysis/plot_p09_results.py \
  --summary results/summary/P09_summary.csv \
  --out-dir figures
```

> **Not:** GitHub repo ayarlarından deponun **Private** olduğundan ve Esma Öztürk'ün collaborator olarak eklendiğinden emin olun. Kampüs/kurumsal ağda `schannel: SEC_E_UNTRUSTED_ROOT` SSL hatası alınırsa farklı ağdan veya uygun sertifika ayarıyla push edin.

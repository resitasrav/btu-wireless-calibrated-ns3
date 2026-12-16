import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "code" / "run_p09.py"


class TestP09RunnerSafety(unittest.TestCase):

    def prepare_v2_repo(self, temp_dir: str) -> tuple[Path, Path, Path, Path]:
        repo = Path(temp_dir) / "repo"
        (repo / "calibration" / "outputs").mkdir(parents=True)
        (repo / "projects" / "P09").mkdir(parents=True)
        (repo / "ns3").mkdir(parents=True)

        cal_path = repo / "calibration" / "outputs" / "class_calibration_v2.json"
        transfer_path = repo / "calibration" / "outputs" / "transfer_24_to_5ghz_v2.json"
        approval_path = repo / "calibration" / "APPROVED_CORE_CALIBRATION_v2.json"

        shutil.copy2(ROOT / "calibration/outputs/class_calibration_v2.json", cal_path)
        shutil.copy2(ROOT / "calibration/outputs/transfer_24_to_5ghz_v2.json", transfer_path)
        shutil.copy2(ROOT / "calibration/APPROVED_CORE_CALIBRATION_v2.json", approval_path)
        shutil.copy2(ROOT / "projects/P09/matrix.json", repo / "projects/P09/matrix.json")
        shutil.copy2(ROOT / "ns3/btu-calibrated-wifi.cc", repo / "ns3/btu-calibrated-wifi.cc")
        return repo, cal_path, approval_path, transfer_path

    def update_approval_hashes(self, approval_path: Path, cal_path: Path, transfer_path: Path) -> None:
        approval = json.loads(approval_path.read_text(encoding="utf-8"))
        approval["sha256"] = hashlib.sha256(cal_path.read_bytes()).hexdigest()
        approval["transfer_sha256"] = hashlib.sha256(transfer_path.read_bytes()).hexdigest()
        approval_path.write_text(json.dumps(approval, indent=2), encoding="utf-8")

    def run_runner(self, repo: Path, cal_path: Path, extra_args=None, dry_run: bool = True):
        command = [
            sys.executable,
            str(RUNNER),
            "--repo-root",
            str(repo),
            "--ns3-root",
            str(repo.parent / "ns3"),
            "--calibration",
            str(cal_path),
        ]
        if dry_run:
            command.append("--dry-run")
        if extra_args:
            command.extend(extra_args)
        return subprocess.run(command, capture_output=True, text=True)

    def test_default_seed_is_passed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, _, _ = self.prepare_v2_repo(temp_dir)
            result = self.run_runner(repo, cal)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--seed=20261005", result.stdout)

    def test_custom_seed_is_passed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, _, _ = self.prepare_v2_repo(temp_dir)
            result = self.run_runner(repo, cal, ["--seed", "12345"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--seed=12345", result.stdout)

    def test_pending_calibration_stops_runner(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, approval, transfer = self.prepare_v2_repo(temp_dir)
            data = json.loads(cal.read_text(encoding="utf-8"))
            data["status"] = "pending_class_measurements"
            cal.write_text(json.dumps(data, indent=2), encoding="utf-8")
            self.update_approval_hashes(approval, cal, transfer)

            result = self.run_runner(repo, cal)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("V2 kalibrasyonunun ders kullanımı onaylı değil", result.stderr)

    def test_fewer_than_four_groups_stops_runner(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, approval, transfer = self.prepare_v2_repo(temp_dir)
            data = json.loads(cal.read_text(encoding="utf-8"))
            data["source_group_ids"] = ["G01", "G02", "G03"]
            cal.write_text(json.dumps(data, indent=2), encoding="utf-8")
            self.update_approval_hashes(approval, cal, transfer)

            result = self.run_runner(repo, cal)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("en az dört geçerli grup", result.stderr)

    def test_missing_p1_stops_runner(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, approval, transfer = self.prepare_v2_repo(temp_dir)
            data = json.loads(cal.read_text(encoding="utf-8"))
            data["n_median"] = None
            cal.write_text(json.dumps(data, indent=2), encoding="utf-8")
            self.update_approval_hashes(approval, cal, transfer)

            result = self.run_runner(repo, cal)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("V2 kalibrasyon değeri geçersiz: n_median", result.stderr)

    def test_tampered_hash_stops_runner(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, _, _ = self.prepare_v2_repo(temp_dir)
            data = json.loads(cal.read_text(encoding="utf-8"))
            data["n_median"] = 0.99
            cal.write_text(json.dumps(data, indent=2), encoding="utf-8")

            result = self.run_runner(repo, cal)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SHA-256 doğrulaması başarısız", result.stderr)

    def test_valid_calibration_allows_dry_run(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, _, _ = self.prepare_v2_repo(temp_dir)
            result = self.run_runner(repo, cal)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[1/40]", result.stdout)
            self.assertIn("[40/40]", result.stdout)
            self.assertIn("pathLossExponent=0.48906", result.stdout)

    def test_existing_csv_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo, cal, _, _ = self.prepare_v2_repo(temp_dir)
            output = Path(temp_dir) / "existing.csv"
            original = "onceki P09 deney verisi\n"
            output.write_text(original, encoding="utf-8")

            result = self.run_runner(repo, cal, ["--output", str(output)], dry_run=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Çıktı dosyası zaten mevcut", result.stderr)
            self.assertEqual(output.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main(verbosity=2)

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "code" / "run_p09.py"

CALIBRATION = {
    "calibration_status": "approved",
    "valid_groups": ["G01", "G02", "G03", "G04"],
    "minimum_comparable_groups": 4,
    "p0_n": 2.0,
    "p1_n": 2.1,
    "p2_n": 2.0,
    "p3_n": 2.2,
    "reference_loss_db": 46.4272
}


class TestP09RunnerSafety(unittest.TestCase):

    def prepare_calibration(self, temp_dir, calibration=None):
        path = Path(temp_dir) / "test_calibration.json"
        data = calibration if calibration is not None else CALIBRATION
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def run_runner(self, temp_dir, calibration_path, extra_args=None):
        command = [
            sys.executable, str(RUNNER),
            "--repo-root", str(ROOT),
            "--ns3-root", str(Path(temp_dir) / "ns3"),
            "--calibration", str(calibration_path),
            "--dry-run"
        ]
        if extra_args:
            command.extend(extra_args)

        return subprocess.run(command, capture_output=True, text=True)

    def test_default_seed_is_passed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir)
            result = self.run_runner(temp_dir, cal)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--seed=20261005", result.stdout)

    def test_custom_seed_is_passed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir)
            result = self.run_runner(
                temp_dir, cal, ["--seed", "12345"]
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--seed=12345", result.stdout)

    def test_pending_calibration_stops_runner(self):
        calibration = dict(CALIBRATION)
        calibration["calibration_status"] = "pending_class_measurements"

        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir, calibration)
            result = self.run_runner(temp_dir, cal)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Kalibrasyon onaylanmadı", result.stderr)

    def test_fewer_than_four_groups_stops_runner(self):
        calibration = dict(CALIBRATION)
        calibration["valid_groups"] = ["G01", "G02", "G03"]

        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir, calibration)
            result = self.run_runner(temp_dir, cal)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Yetersiz geçerli ölçüm grubu", result.stderr)

    def test_missing_p1_stops_runner(self):
        calibration = dict(CALIBRATION)
        calibration["p1_n"] = None

        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir, calibration)
            result = self.run_runner(temp_dir, cal)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("p1_n eksik veya geçersiz", result.stderr)

    def test_valid_calibration_allows_dry_run(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir)
            result = self.run_runner(temp_dir, cal)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[1/40]", result.stdout)
            self.assertIn("pathLossExponent=2.1", result.stdout)

    def test_existing_csv_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal = self.prepare_calibration(temp_dir)
            output = Path(temp_dir) / "existing.csv"
            original = "onceki P09 deney verisi\n"
            output.write_text(original, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable, str(RUNNER),
                    "--repo-root", str(ROOT),
                    "--ns3-root", str(Path(temp_dir) / "ns3"),
                    "--calibration", str(cal),
                    "--output", str(output)
                ],
                capture_output=True,
                text=True
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Çıktı dosyası zaten mevcut", result.stderr)
            self.assertEqual(
                output.read_text(encoding="utf-8"), original
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

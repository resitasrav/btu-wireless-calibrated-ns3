import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_matrix.py"
MATRIX = ROOT / "projects" / "P09" / "matrix.json"

CALIBRATION = {
    "calibration_status": "approved",
    "valid_groups": ["G01", "G02", "G03", "G04"],
    "minimum_comparable_groups": 4,
    "p0_n": 2.0,
    "p1_n": 2.1,
    "p2_n": 2.0,
    "p3_n": 2.2
}


class TestRunnerSafety(unittest.TestCase):

    def run_dry(self, calibration_path, temp_dir, extra_args=None):
        command = [
            sys.executable, str(RUNNER),
            "--ns3-root", str(Path(temp_dir) / "ns3"),
            "--matrix", str(MATRIX),
            "--calibration", str(calibration_path),
            "--dry-run"
        ]
        if extra_args:
            command.extend(extra_args)

        return subprocess.run(
            command, capture_output=True, text=True
        )

    def test_default_seed_is_passed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal_path = Path(temp_dir) / "calibration.json"
            cal_path.write_text(json.dumps(CALIBRATION), encoding="utf-8")

            result = self.run_dry(cal_path, temp_dir)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--seed=20261005", result.stdout)

    def test_custom_seed_is_passed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal_path = Path(temp_dir) / "calibration.json"
            cal_path.write_text(json.dumps(CALIBRATION), encoding="utf-8")

            result = self.run_dry(
                cal_path, temp_dir, ["--seed", "12345"]
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--seed=12345", result.stdout)

    def test_existing_csv_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cal_path = Path(temp_dir) / "calibration.json"
            cal_path.write_text(json.dumps(CALIBRATION), encoding="utf-8")

            output_path = Path(temp_dir) / "existing.csv"
            original = "onceki deney verisi\n"
            output_path.write_text(original, encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable, str(RUNNER),
                    "--ns3-root", str(Path(temp_dir) / "ns3"),
                    "--matrix", str(MATRIX),
                    "--calibration", str(cal_path),
                    "--output", str(output_path)
                ],
                capture_output=True,
                text=True
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Çıktı dosyası zaten mevcut", result.stderr)
            self.assertEqual(
                output_path.read_text(encoding="utf-8"), original
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

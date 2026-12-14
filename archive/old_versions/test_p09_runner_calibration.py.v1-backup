#!/usr/bin/env python3
"""P09 ortak sinif kalibrasyonu runner testleri."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_matrix.py"
MATRIX = ROOT / "projects" / "P09" / "matrix.json"


class TestP09RunnerCalibration(unittest.TestCase):

    def run_runner(self, calibration):
        with tempfile.TemporaryDirectory() as temp_dir:
            calibration_path = Path(temp_dir) / "calibration.json"
            calibration_path.write_text(
                json.dumps(calibration),
                encoding="utf-8"
            )

            return subprocess.run(
                [
                    sys.executable, str(RUNNER),
                    "--ns3-root", str(Path(temp_dir) / "ns3"),
                    "--matrix", str(MATRIX),
                    "--calibration", str(calibration_path),
                    "--dry-run"
                ],
                capture_output=True,
                text=True
            )

    def test_missing_p1_stops_runner(self):
        calibration = {
            "calibration_status": "approved",
            "valid_groups": ["G01", "G02", "G03", "G04"],
            "minimum_comparable_groups": 4,
            "p0_n": 2.0,
            "p1_n": None,
            "p2_n": None,
            "p3_n": None
        }

        result = self.run_runner(calibration)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Kalibrasyon bekleniyor", result.stderr)


    def test_pending_calibration_stops_runner(self):
        calibration = {
            "calibration_status": "pending_class_measurements",
            "valid_groups": ["G01", "G02", "G03", "G04"],
            "minimum_comparable_groups": 4,
            "p0_n": 2.0,
            "p1_n": 2.1,
            "p2_n": 2.0,
            "p3_n": 2.2
        }

        result = self.run_runner(calibration)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Kalibrasyon onaylanmadı", result.stderr)

    def test_fewer_than_four_groups_stops_runner(self):
        calibration = {
            "calibration_status": "approved",
            "valid_groups": ["G01", "G02", "G03"],
            "minimum_comparable_groups": 4,
            "p0_n": 2.0,
            "p1_n": 2.1,
            "p2_n": 2.0,
            "p3_n": 2.2
        }

        result = self.run_runner(calibration)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Yetersiz geçerli ölçüm grubu", result.stderr)
    def test_valid_p1_allows_dry_run(self):
        calibration = {
            "calibration_status": "approved",
            "valid_groups": ["G01", "G02", "G03", "G04"],
            "minimum_comparable_groups": 4,
            "p0_n": 2.0,
            "p1_n": 2.1,
            "p2_n": 2.0,
            "p3_n": 2.2
        }

        result = self.run_runner(calibration)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[1/40]", result.stdout)
        self.assertIn("pathLossExponent=2.1", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)

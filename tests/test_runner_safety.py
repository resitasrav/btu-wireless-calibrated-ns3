import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_matrix.py"
MATRIX = ROOT / "projects" / "P09" / "matrix.json"
from scripts.run_matrix import plan_runs, read_json


class TestRunnerSafety(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

        self.calibration = self.root / "class_calibration_v2.json"
        self.transfer = self.root / "transfer_24_to_5ghz_v2.json"
        self.lock = self.root / "APPROVED_CORE_CALIBRATION_v2.json"
        self.matrix = self.root / "matrix.json"

        shutil.copy2(ROOT / "calibration/outputs/class_calibration_v2.json",
                     self.calibration)
        shutil.copy2(ROOT / "calibration/outputs/transfer_24_to_5ghz_v2.json",
                     self.transfer)
        shutil.copy2(ROOT / "calibration/APPROVED_CORE_CALIBRATION_v2.json",
                     self.lock)

        matrix_data = json.loads(MATRIX.read_text(encoding="utf-8"))
        self.matrix.write_text(
            json.dumps(matrix_data, indent=2),
            encoding="utf-8"
        )

    def run_dry(self, output=None):
        command = [
            sys.executable, str(RUNNER),
            "--repo-root", str(ROOT),
            "--ns3-root", str(self.root / "ns3"),
            "--matrix", str(self.matrix),
            "--calibration", str(self.calibration),
            "--dry-run"
        ]
        if output is not None:
            command.extend(["--output", str(output)])

        return subprocess.run(command, capture_output=True, text=True)

    def test_default_seed_is_used(self):
        result = self.run_dry()

        self.assertEqual(result.returncode, 0, result.stderr)
        matrix = read_json(self.matrix)
        calibration = read_json(self.calibration)
        plan = plan_runs(matrix, calibration, self.root / "out.csv")
        self.assertTrue(all(key[3] == "20261005" for key, _ in plan))
        self.assertNotIn("--seed=", result.stdout)

    def test_custom_seed_from_matrix_is_passed(self):
        matrix_data = json.loads(self.matrix.read_text(encoding="utf-8"))
        matrix_data["base_args"]["seed"] = 12345
        self.matrix.write_text(
            json.dumps(matrix_data, indent=2),
            encoding="utf-8"
        )

        result = self.run_dry()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--seed=12345", result.stdout)

    def test_existing_csv_is_not_deleted(self):
        ns3 = self.root / "ns3"
        (ns3 / "scratch").mkdir(parents=True)
        (ns3 / "ns3").write_text("#!/bin/sh\n", encoding="utf-8")
        output = self.root / "existing.csv"
        original = "onceki deney verisi\n"
        output.write_text(original, encoding="utf-8")

        result = subprocess.run(
            [
                sys.executable, str(RUNNER),
                "--repo-root", str(ROOT),
                "--ns3-root", str(self.root / "ns3"),
                "--matrix", str(self.matrix),
                "--calibration", str(self.calibration),
                "--output", str(output)
            ],
            capture_output=True,
            text=True
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Çıktı/manifest zaten var", result.stderr)
        self.assertEqual(output.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main(verbosity=2)

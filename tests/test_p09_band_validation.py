#!/usr/bin/env python3
"""P09 bant bilgisi dogrulama testleri."""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "estimate_calibration.py"

FIELDS = [
    "unit_id", "session_id", "device_id", "bssid",
    "band_ghz", "distance_m", "sample", "rssi_dbm", "notes"
]


class TestP09BandValidation(unittest.TestCase):

    def run_calibration(self, band_value, selected_band):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "measurements.csv"

            with csv_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=FIELDS)
                writer.writeheader()

                for distance, rssi in [(1, -40), (2, -46), (4, -52)]:
                    writer.writerow({
                        "unit_id": "G01",
                        "session_id": "S01",
                        "device_id": "Laptop",
                        "bssid": "AA:BB:CC:DD:EE:FF",
                        "band_ghz": band_value,
                        "distance_m": distance,
                        "sample": 1,
                        "rssi_dbm": rssi,
                        "notes": "test"
                    })

            return subprocess.run(
                [
                    sys.executable, str(SCRIPT), str(csv_path),
                    "--band-ghz", str(selected_band),
                    "--output-json", str(Path(temp_dir) / "output.json"),
                    "--summary-csv", str(Path(temp_dir) / "summary.csv")
                ],
                capture_output=True,
                text=True
            )

    def test_wrong_band_is_reported(self):
        result = self.run_calibration("5.0", 2.4)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Bant uyusmazligi", result.stderr)

    def test_empty_band_is_not_silently_accepted(self):
        result = self.run_calibration("", 5.0)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("band_ghz alani bos", result.stderr)

    def test_invalid_band_is_rejected(self):
        result = self.run_calibration("7.0", 5.0)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Gecersiz bant", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

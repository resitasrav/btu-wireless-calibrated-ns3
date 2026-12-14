import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.run_matrix import (
    PreflightError,
    read_json,
    validate_approved_calibration,
)

ROOT = Path(__file__).resolve().parents[1]


class TestP09RunnerCalibrationV2(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)
        self.output_dir = self.root / "calibration" / "outputs"
        self.output_dir.mkdir(parents=True)

        self.calibration = self.output_dir / "class_calibration_v2.json"
        self.transfer = self.output_dir / "transfer_24_to_5ghz_v2.json"
        self.lock = self.root / "calibration" / "APPROVED_CORE_CALIBRATION_v2.json"

        shutil.copy2(
            ROOT / "calibration/outputs/class_calibration_v2.json",
            self.calibration
        )
        shutil.copy2(
            ROOT / "calibration/outputs/transfer_24_to_5ghz_v2.json",
            self.transfer
        )
        shutil.copy2(
            ROOT / "calibration/APPROVED_CORE_CALIBRATION_v2.json",
            self.lock
        )

    def update_lock(self, calibration=True, transfer=False):
        data = json.loads(self.lock.read_text(encoding="utf-8"))

        if calibration:
            data["sha256"] = hashlib.sha256(
                self.calibration.read_bytes()
            ).hexdigest()

        if transfer:
            data["transfer_sha256"] = hashlib.sha256(
                self.transfer.read_bytes()
            ).hexdigest()

        self.lock.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )

    def validate(self):
        cal = read_json(self.calibration)
        validate_approved_calibration(cal, self.calibration, self.lock)

    def change_calibration(self, key, value):
        data = read_json(self.calibration)
        data[key] = value
        self.calibration.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )
        self.update_lock(calibration=True)

    def test_valid_v2_calibration_is_accepted(self):
        self.validate()

    def test_tampered_calibration_is_rejected(self):
        data = read_json(self.calibration)
        data["n_median"] = 0.9
        self.calibration.write_text(json.dumps(data), encoding="utf-8")

        with self.assertRaisesRegex(PreflightError, "SHA-256"):
            self.validate()

    def test_tampered_transfer_is_rejected(self):
        data = read_json(self.transfer)
        data["reference_loss_delta_db"] = 5.0
        self.transfer.write_text(json.dumps(data), encoding="utf-8")

        with self.assertRaisesRegex(PreflightError, "SHA-256"):
            self.validate()

    def test_pending_calibration_is_rejected(self):
        self.change_calibration("status", "PENDING")

        with self.assertRaisesRegex(PreflightError, "beş grup"):
            self.validate()

    def test_wrong_group_count_is_rejected(self):
        self.change_calibration("unit_count", 3)

        with self.assertRaisesRegex(PreflightError, "beş grup"):
            self.validate()

    def test_wrong_source_groups_are_rejected(self):
        self.change_calibration("source_group_ids", ["G01", "G02", "G03"])

        with self.assertRaisesRegex(PreflightError, "beş grup"):
            self.validate()

    def test_invalid_exponent_order_is_rejected(self):
        self.change_calibration("n_q1", 1.8)

        with self.assertRaisesRegex(PreflightError, "tutarsız"):
            self.validate()

    def test_wrong_reference_loss_is_rejected(self):
        self.change_calibration("reference_loss_db", 46.427183)

        with self.assertRaisesRegex(PreflightError, "2,4 GHz"):
            self.validate()

    def test_wrong_transfer_policy_is_rejected(self):
        data = read_json(self.transfer)
        data["policy"] = "different_policy"
        self.transfer.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )
        self.update_lock(calibration=False, transfer=True)

        with self.assertRaisesRegex(PreflightError, "varsayımları"):
            self.validate()


if __name__ == "__main__":
    unittest.main(verbosity=2)

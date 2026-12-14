import csv
import tempfile
import unittest
from pathlib import Path

from scripts.p09_band_analysis import AnalysisError, analyze, friis_1m, load_calibration

ROOT = Path(__file__).resolve().parents[1]
CAL = ROOT / "calibration/outputs/class_calibration_v2.json"
TRANSFER = ROOT / "calibration/outputs/transfer_24_to_5ghz_v2.json"


class TestP09BandAnalysis(unittest.TestCase):

    def setUp(self):
        self.cal, _ = load_calibration(CAL, TRANSFER)
        self.rows = self.make_rows()

    @staticmethod
    def make_rows():
        rows = []
        for model, exponent in (("P0-textbook", 2.0), ("P1-calibrated", 0.48906)):
            for distance in (5, 15):
                for run in range(1, 6):
                    for band in (2.4, 5.0):
                        rows.append({
                            "project_id": "P09",
                            "scenario_id": f"{'b2p4' if band == 2.4 else 'b5p0'}-d{distance}-{'P0' if model.startswith('P0-') else 'P1'}",
                            "model_label": model,
                            "standard": "ax",
                            "band_ghz": str(band),
                            "channel_width_mhz": "20",
                            "topology": "ring",
                            "ap_placement": "center",
                            "n_sta": "10",
                            "distance_m": str(distance),
                            "path_loss_exponent": str(exponent),
                            "reference_loss_db": f"{friis_1m(band):.6f}",
                            "tx_power_dbm": "18",
                            "offered_load_mbps_per_sta": "2",
                            "packet_size": "1200",
                            "enable_rts": "0",
                            "rate_manager": "ideal",
                            "data_mode": "HeMcs4",
                            "mobility_speed_mps": "0",
                            "seed": "20261005",
                            "run": str(run),
                            "aggregate_throughput_mbps": "18" if band == 2.4 else "16",
                            "pdr_pct": "99" if band == 2.4 else "97",
                            "mean_delay_ms": "4" if band == 2.4 else "5",
                            "jain_fairness": "0.99" if band == 2.4 else "0.98",
                        })
        return rows

    def run_analysis(self, rows):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "raw.csv"
            with path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            return analyze(path, self.cal)

    def test_valid_data_creates_20_matched_pairs(self):
        paired, summary = self.run_analysis(self.rows)
        self.assertEqual(len(paired), 20)
        self.assertEqual(summary["matched_pairs"], 20)
        self.assertAlmostEqual(summary["reference_loss_delta_db"], 6.375175, places=5)

    def test_wrong_5ghz_reference_loss_is_rejected(self):
        rows = [dict(row) for row in self.rows]
        next(r for r in rows if r["band_ghz"] == "5.0")["reference_loss_db"] = "40.052008"
        with self.assertRaisesRegex(AnalysisError, "referans kaybı"):
            self.run_analysis(rows)

    def test_wrong_p1_exponent_is_rejected(self):
        rows = [dict(row) for row in self.rows]
        next(r for r in rows if r["model_label"].startswith("P1-"))["path_loss_exponent"] = "2.0"
        with self.assertRaisesRegex(AnalysisError, "beklenen"):
            self.run_analysis(rows)

    def test_missing_band_pair_is_rejected(self):
        with self.assertRaisesRegex(AnalysisError, "40 satır"):
            self.run_analysis(self.rows[:-1])

    def test_invalid_pdr_is_rejected(self):
        rows = [dict(row) for row in self.rows]
        rows[0]["pdr_pct"] = "101"
        with self.assertRaisesRegex(AnalysisError, "PDR"):
            self.run_analysis(rows)


    def test_wrong_transfer_reference_loss_is_rejected(self):
        import json

        with tempfile.TemporaryDirectory() as folder:
            transfer_path = Path(folder) / "transfer.json"
            data = json.loads(TRANSFER.read_text(encoding="utf-8"))
            data["reference_loss_target_db"] = 40.052008
            transfer_path.write_text(json.dumps(data), encoding="utf-8")

            with self.assertRaisesRegex(AnalysisError, "referans kaybı"):
                load_calibration(CAL, transfer_path)

    def test_scenario_id_mismatch_is_rejected(self):
        rows = [dict(row) for row in self.rows]
        rows[0]["scenario_id"] = "b5p0-d15-P1"
        with self.assertRaisesRegex(AnalysisError, "senaryo"):
            self.run_analysis(rows)


if __name__ == "__main__":
    unittest.main(verbosity=2)

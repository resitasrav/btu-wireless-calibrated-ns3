"""student_pilot.py: fixture tests, no actual ns-3 program executed."""
from __future__ import annotations

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("student_pilot", ROOT / "scripts/student_pilot.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class StudentPilotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cal = {"calibration_id": "class_calibration_v2", "n_textbook": 2.0,
                    "n_median": 0.48906}
        self.matrix = {
            "project_id": "P06", "runner": "common", "runs": [1, 2, 3, 4, 5],
            "base_args": {"bandGHz": 5.0, "distanceM": 8, "standard": "ax"},
            "cases": [
                {"scenario_id": "distanceM-2-P0", "args": {
                    "distanceM": 2, "modelLabel": "P0-textbook", "pathLossExponent": "$N_TEXTBOOK"}},
                {"scenario_id": "distanceM-2-P1", "args": {
                    "distanceM": 2, "modelLabel": "P1-calibrated", "pathLossExponent": "$N_MEDIAN"}},
                {"scenario_id": "distanceM-5-P0", "args": {
                    "distanceM": 5, "modelLabel": "P0-textbook", "pathLossExponent": "$N_TEXTBOOK"}}
            ],
        }

    def write_result(self, rows):
        path = self.root / "P06_pilot.csv"
        fieldnames = [
            "project_id", "scenario_id", "model_label", "run", "band_ghz", "distance_m",
            "path_loss_exponent", "reference_loss_db", "aggregate_throughput_mbps",
            "pdr_pct", "mean_delay_ms", "jain_fairness"]
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        manifest = path.with_suffix(".csv.manifest.json")
        manifest.write_text(json.dumps({"status": "complete", "run_count": len(rows)}))
        return path, manifest

    def sample_rows(self):
        base = {"project_id": "P06", "run": "1", "band_ghz": "5.0",
                "distance_m": "2.0", "reference_loss_db": "46.427183",
                "aggregate_throughput_mbps": "3.0", "pdr_pct": "95",
                "mean_delay_ms": "2.4", "jain_fairness": "0.91"}
        a = {**base, "scenario_id": "distanceM-2-P0",
             "model_label": "P0-textbook", "path_loss_exponent": "2.000000"}
        b = {**base, "scenario_id": "distanceM-2-P1",
             "model_label": "P1-calibrated", "path_loss_exponent": "0.489060"}
        return [a, b]

    def test_selects_matched_p06_pair(self):
        pair = mod.select_pilot_cases(self.matrix)
        self.assertEqual([x["scenario_id"] for x in pair],
                         ["distanceM-2-P0", "distanceM-2-P1"])

    def test_12_common_matrices_have_matching_pairs(self):
        ids = ("P01","P02","P04","P05","P06","P07","P08","P09",
               "P10","P11","P13","P16")
        for project in ids:
            with self.subTest(project=project):
                m = json.loads((ROOT/"projects"/project/"matrix.json").read_text())
                cases = mod.select_pilot_cases(m)
                self.assertEqual(len(cases), 4 if project=="P09" else 2)
                self.assertTrue(all(c["args"]["modelLabel"].startswith(("P0-","P1-"))
                                    for c in cases))
                self.assertEqual(len(m["runs"]), 5)

    def test_specialized_matrix_not_supported(self):
        m = {**self.matrix, "runner": "specialized"}
        with self.assertRaises(mod.PilotError):
            mod.select_pilot_cases(m)

    def test_mismatched_scenario_pair_refused(self):
        m = dict(self.matrix)
        m["cases"] = [
            self.matrix["cases"][0],
            {"scenario_id": "bad", "args": {
                "distanceM": 9, "modelLabel": "P1-calibrated",
                "pathLossExponent": "$N_MEDIAN"}}
        ]
        with self.assertRaises(mod.PilotError):
            mod.select_pilot_cases(m)

    def test_pilot_csv_pass(self):
        rows = self.sample_rows()
        csv_file, manifest = self.write_result(rows)
        result = mod.verify_pilot(csv_file, self.matrix["cases"][:2],
                                  self.matrix, self.cal, manifest)
        self.assertEqual(result["status"], "pilot_pass")
        self.assertEqual(result["runs"], 2)

    def test_wrong_model_exponent_fails(self):
        rows = self.sample_rows()
        rows[1]["path_loss_exponent"] = "2.0"
        csv_file, manifest = self.write_result(rows)
        with self.assertRaisesRegex(mod.PilotError, "path_loss_exponent"):
            mod.verify_pilot(csv_file, self.matrix["cases"][:2],
                             self.matrix, self.cal, manifest)

    def test_invalid_jain_fails(self):
        rows = self.sample_rows()
        rows[0]["jain_fairness"] = "1.3"
        csv_file, manifest = self.write_result(rows)
        with self.assertRaisesRegex(mod.PilotError, "Jain"):
            mod.verify_pilot(csv_file, self.matrix["cases"][:2],
                             self.matrix, self.cal, manifest)

    def test_both_zero_throughput_fails(self):
        rows = self.sample_rows()
        for row in rows:
            row["aggregate_throughput_mbps"] = "0"
        csv_file, manifest = self.write_result(rows)
        with self.assertRaisesRegex(mod.PilotError, "throughput"):
            mod.verify_pilot(csv_file, self.matrix["cases"][:2],
                             self.matrix, self.cal, manifest)

    def test_missing_manifest_fails(self):
        csv_file, manifest = self.write_result(self.sample_rows())
        manifest.unlink()
        with self.assertRaisesRegex(mod.PilotError, "manifesti"):
            mod.verify_pilot(csv_file, self.matrix["cases"][:2],
                             self.matrix, self.cal, manifest)

    def test_bad_manifest_run_count_fails(self):
        csv_file, manifest = self.write_result(self.sample_rows())
        manifest.write_text(json.dumps({"status":"complete","run_count":1}))
        with self.assertRaisesRegex(mod.PilotError, "manifesti"):
            mod.verify_pilot(csv_file, self.matrix["cases"][:2],
                             self.matrix, self.cal, manifest)


if __name__ == "__main__":
    unittest.main()

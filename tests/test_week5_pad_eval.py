import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SPEC = importlib.util.spec_from_file_location("week5_pad_eval", Path(__file__).resolve().parents[1] / "src/week5_pad_eval.py")
pad = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pad)


class Week5PadTests(unittest.TestCase):
    def test_generated_figures_match_the_recorded_execution_hashes(self):
        receipt = pad.read_json(pad.EVAL / "week5_figure_execution.json")
        self.assertEqual(receipt["status"], "PASS")
        self.assertEqual(len(receipt["outputs"]), 5)
        for rel, value in {**receipt["inputs"], **receipt["outputs"]}.items():
            self.assertEqual(pad.digest(pad.ROOT / rel), value)

    def test_recorded_results_reproduce_every_summary_metric(self):
        with (pad.EVAL / "week5_evaluation_results.csv").open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({(r["model"], r["id"]) for r in rows}), 30)
        summary = pad.read_json(pad.EVAL / "week5_evaluation_summary.json")
        for row in rows:
            row["attempted"] = row["attempted"] == "True"
            if row["status"] == "OK":
                row["correct"] = int(row["correct"])
                row["inference_ms"] = float(row["inference_ms"])
                self.assertEqual(row["correct"], int(row["prediction"] == row["ground_truth"]))
        for model in pad.IDS:
            result = pad.metrics([r for r in rows if r["model"] == model])
            self.assertEqual(result, summary["models"][model])
            self.assertEqual((result["planned"], result["scored"], result["errors"]), (10, 10, 0))

    def test_qualified_preview_has_closed_overlap_review(self):
        review = pad.read_json(pad.EVAL / "week5_external_qualification.json")
        self.assertEqual(review["license"], "CC-BY-NC-4.0")
        self.assertEqual(review["development_rows_checked"], 494189)
        self.assertEqual((review["exact_matches"], review["unresolved_near_candidates"]), (0, 0))
        self.assertEqual(review["reviewed_near_rejections"], review["near_candidates"])
        self.assertEqual(review["consent"], "Not independently verified")

    def test_result_rows_are_bound_to_the_spec_and_checkpoints(self):
        config = pad.read_json(pad.EVAL / "week5_model_candidates.json")["candidates"]
        spec = {r["id"]: r for r in pad.load_spec()}
        with (pad.EVAL / "week5_evaluation_results.csv").open(newline="", encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                self.assertEqual(row["checkpoint_sha256"], config[row["model"]]["sha256"])
                self.assertEqual(row["category"], spec[row["id"]]["category"])
                self.assertEqual(row["ground_truth"], spec[row["id"]]["ground_truth"])
        summary = pad.read_json(pad.EVAL / "week5_evaluation_summary.json")
        self.assertEqual(summary["spec_sha256"], pad.digest(pad.EVAL / "week5_private_eval.json"))
        self.assertEqual(summary["results_sha256"], pad.digest(pad.EVAL / "week5_evaluation_results.csv"))

    def test_approved_design_has_exact_category_coverage(self):
        spec = pad.load_spec()
        self.assertEqual(len(spec), 10)
        self.assertEqual(pad.Counter(row["category"] for row in spec), pad.COUNTS)
        self.assertTrue(all(row["ground_truth"] == ("bona_fide" if row["category"] == "bona_fide" else "spoof") for row in spec))

    def test_blocked_run_has_no_manufactured_observations(self):
        config = pad.read_json(pad.EVAL / "week5_model_candidates.json")
        rows = pad.blocked_rows(config, pad.load_spec())
        self.assertEqual(len(rows), 30)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            pad.save_results(output, rows, None)
            summary = pad.read_json(output / "week5_evaluation_summary.json")
            self.assertEqual(summary["status"], "HOLD")
            with (output / "week5_evaluation_results.csv").open(newline="") as stream:
                for row in csv.DictReader(stream):
                    self.assertEqual(row["status"], "Not Tested")
                    self.assertFalse(row["prediction"] or row["inference_ms"] or row["correct"])
            for result in summary["models"].values():
                self.assertEqual(result["attempted"], 0)
                self.assertIsNone(result["accuracy_scored"])
                self.assertIsNone(result["median_forward_ms"])

    def test_rates_report_success_coverage_and_errors_separately(self):
        rows = [
            {"category": "bona_fide", "ground_truth": "bona_fide", "status": "OK", "attempted": True,
             "prediction": "spoof", "correct": 0, "inference_ms": 10},
            {"category": "mobile_replay", "ground_truth": "spoof", "status": "OK", "attempted": True,
             "prediction": "bona_fide", "correct": 0, "inference_ms": 20},
            {"category": "display_replay", "ground_truth": "spoof", "status": "OK", "attempted": True,
             "prediction": "spoof", "correct": 1, "inference_ms": 30},
            {"category": "display_replay", "ground_truth": "spoof", "status": "ERROR", "attempted": True},
        ]
        result = pad.metrics(rows)
        self.assertEqual((result["attempted"], result["scored"], result["errors"]), (4, 3, 1))
        self.assertEqual(result["accuracy_scored"], 1 / 3)
        self.assertEqual(result["correct_over_planned"], 1 / 4)
        self.assertEqual((result["apcer"], result["bpcer"], result["acer"]), (0.5, 1, 0.75))
        self.assertEqual(result["median_forward_ms"], 20)
        self.assertEqual(result["by_category"]["display_replay"], {"planned": 2, "scored": 1, "error_rate_scored": 0})

    def test_empty_class_denominator_is_unavailable(self):
        result = pad.metrics([{"category": "bona_fide", "ground_truth": "bona_fide", "status": "OK",
                              "attempted": True, "prediction": "bona_fide", "correct": 1, "inference_ms": 1}])
        self.assertIsNone(result["apcer"])
        self.assertIsNone(result["acer"])
        self.assertIsNone(result["by_category"]["display_replay"]["error_rate_scored"])

    def test_missing_consent_stops_before_opening_any_sample(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            pad.write_json(folder / "approval.json", {"consent_verified": True})
            with self.assertRaisesRegex(ValueError, "has not confirmed"):
                pad.inspect_private(folder, pad.load_spec())

    def test_coursework_repository_cannot_hold_private_inputs(self):
        with self.assertRaisesRegex(ValueError, "separate authorised"):
            pad.inspect_private(pad.ROOT, pad.load_spec())

    def test_checkpoint_hash_rejects_unapproved_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "test-weight"
            file.write_bytes(b"test only")
            with self.assertRaisesRegex(ValueError, "Hash mismatch"):
                pad.verified(file, "0" * 64)


if __name__ == "__main__":
    unittest.main()

import json
import subprocess
import sys
import unittest

from lab import HERE, accepted, score


class InvoiceEconomicsTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((HERE / "scenario.json").read_text(encoding="utf-8"))

    def test_bill_and_retries(self):
        a = score(self.config)["strategies"]["A"]
        self.assertEqual((a["api_cents"], a["attempts"], a["retries"]), (800, 120, 20))
        self.assertEqual(a["reconstructed_by_category_cents"]["cache_write"], 80)
        self.assertTrue(a["reconciled"])

    def test_cost_rank_reverses_and_quality_blocks_both(self):
        report = score(self.config)
        a, b = (report["strategies"][m] for m in ("A", "B"))
        self.assertLess(a["api_cents"], b["api_cents"])
        self.assertEqual(a["api_cents_per_model_accepted_invoice"], "20.00")
        self.assertEqual(b["api_cents_per_model_accepted_invoice"], "12.50")
        self.assertFalse(a["passes_quality_floor"])
        self.assertFalse(b["passes_quality_floor"])
        self.assertTrue(report["decision"].startswith("NO ROLLOUT"))

    def test_review_and_manual_fallback_count_on_equal_workload(self):
        report = score(self.config)
        self.assertEqual(report["manual_full_batch_cents"], 15000)
        self.assertEqual(report["strategies"]["A"]["full_batch_with_fallback_cents"], 12300)
        self.assertEqual(report["strategies"]["B"]["full_batch_with_fallback_cents"], 6500)

    def test_equal_total_does_not_hide_category_gaps(self):
        invoice = self.config["strategies"]["A"]["provider_invoice_cents"]
        invoice["input"] += 1
        invoice["output"] -= 1
        self.config["min_acceptance_percent"] = 80
        report = score(self.config)
        self.assertEqual(sum(report["strategies"]["A"]["variance_by_category_cents"].values()), 0)
        self.assertTrue(report["decision"].startswith("HOLD"))

    def test_pilot_when_quality_and_cost_pass(self):
        self.config["min_acceptance_percent"] = 80
        self.assertEqual(score(self.config)["decision"], "PILOT CANDIDATE: B")

    def test_no_pilot_when_labor_model_erases_savings(self):
        self.config["min_acceptance_percent"] = 80
        self.config["strategies"]["B"]["review_seconds_per_invoice"] = 180
        self.assertTrue(score(self.config)["decision"].startswith("NO ROLLOUT"))

    def test_zero_hits_have_undefined_unit_cost(self):
        self.config["strategies"]["B"]["correct_first_count"] = 0
        self.assertIsNone(score(self.config)["strategies"]["B"]["api_cents_per_model_accepted_invoice"])

    def test_contradictory_counts_are_rejected(self):
        self.config["strategies"]["A"]["retry_count"] = 90
        with self.assertRaises(ValueError):
            score(self.config)

    def test_answer_key_rejects_missing_or_wrong_type(self):
        self.assertFalse(accepted({}, {"total_cents": 1}, ["total_cents"]))
        self.assertFalse(accepted({"total_cents": True}, {"total_cents": 1}, ["total_cents"]))

    def test_cli_matches_saved_scorecard(self):
        completed = subprocess.run([sys.executable, str(HERE / "lab.py")], cwd=HERE.parent,
                                   check=True, text=True, capture_output=True)
        expected = json.loads((HERE / "sample-output.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(completed.stdout), expected)


if __name__ == "__main__":
    unittest.main()

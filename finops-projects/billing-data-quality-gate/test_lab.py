from pathlib import Path
import unittest

from lab import demo, evaluate, combined


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = {row["scenario"]: row for row in demo(Path(__file__).with_name("fixtures"))}

    def test_aws_ready_with_signed_adjustment(self):
        aws = self.report["initial_missing"]["providers"][0]
        self.assertEqual((aws["status"], aws["observed_cents"]), ("READY", 9200))

    def test_missing_holds_combined(self):
        row = self.report["initial_missing"]
        self.assertEqual(row["providers"][1]["missing"], ["B"])
        self.assertEqual(row["combined"], {"status": "HOLD", "published_cents": None})

    def test_same_run_releases(self):
        self.assertEqual(self.report["matching_late_partition"]["combined"],
                         {"status": "READY", "published_cents": 21200})

    def test_duplicate_rejected_without_double_counting(self):
        azure = self.report["duplicate"]["providers"][1]
        self.assertEqual((azure["status"], azure["observed_cents"]), ("REJECTED", 12000))
        self.assertIn("duplicate partition: B", azure["errors"])

    def test_invoice_variance_holds_despite_completeness(self):
        azure = self.report["invoice_variance"]["providers"][1]
        self.assertEqual((azure["status"], azure["missing"], azure["difference_cents"]),
                         ("HOLD", [], -100))

    def test_wrong_run_rejected(self):
        azure = self.report["wrong_run"]["providers"][1]
        self.assertEqual((azure["status"], azure["observed_cents"]), ("REJECTED", 7000))
        self.assertIn("wrong provider or run: B", azure["errors"])

    def test_equal_total_is_not_proof_of_completeness(self):
        azure = self.report["equal_total_but_missing"]["providers"][1]
        self.assertEqual((azure["status"], azure["difference_cents"], azure["missing"]),
                         ("HOLD", 0, ["B"]))

    def test_invalid_fractional_cents_are_rejected(self):
        control = {"provider": "AWS", "run": "r", "partitions": ["A"], "invoice_cents": 1}
        row = {"provider": "AWS", "run": "r", "partition": "A", "amounts_cents": [1.0]}
        self.assertEqual(evaluate(control, [row])["status"], "REJECTED")

    def test_empty_feed_does_not_publish(self):
        self.assertEqual(combined([]), {"status": "HOLD", "published_cents": None})

    def test_provider_coverage(self):
        aws, azure = self.report["matching_late_partition"]["providers"]
        unrelated = {**azure, "provider": "Unexpected"}
        for results in ([aws], [azure], [aws, aws], [aws, azure, aws],
                        [aws, unrelated], [aws, azure, unrelated]):
            with self.subTest(results=results):
                self.assertEqual(combined(results), {"status": "HOLD", "published_cents": None})
        self.assertEqual(combined([azure, aws]), {"status": "READY", "published_cents": 21200})

    def test_invalid_expected_coverage_holds(self):
        aws, azure = self.report["matching_late_partition"]["providers"]
        for expected in ((), ("AWS", "AWS")):
            with self.subTest(expected=expected):
                self.assertEqual(combined([aws, azure], expected_providers=expected),
                                 {"status": "HOLD", "published_cents": None})

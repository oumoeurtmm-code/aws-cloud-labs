from decimal import Decimal as D
from pathlib import Path
import subprocess
import sys
import unittest

from lab import Rates, compare, minimum_reads

ROOT = Path(__file__).resolve().parent


class CacheEconomicsTests(unittest.TestCase):
    def setUp(self):
        self.rates = Rates(D("2"), D("3.5"), D("0.5"))

    def test_minimum_is_strictly_profitable_not_a_tie(self):
        self.assertEqual(minimum_reads(self.rates), 2)
        self.assertEqual(compare(self.rates, 100_000, 1, 1, 2)[2], D("0"))
        self.assertEqual(compare(self.rates, 100_000, 1, 2, 2)[2], D("0.15"))

    def test_cold_window_costs_more(self):
        self.assertEqual(compare(self.rates, 100_000, 1, 0, 2)[2], D("-0.15"))

    def test_bypasses_increase_both_costs_equally(self):
        before = compare(self.rates, 100_000, 1, 2, 0)
        after = compare(self.rates, 100_000, 1, 2, 3)
        self.assertEqual(tuple(y - x for x, y in zip(before, after)),
                         (D("0.60"), D("0.60"), D("0")))

    def test_rewrites_can_flip_the_recommendation(self):
        self.assertEqual(compare(self.rates, 100_000, 3, 2, 2)[2], D("-0.15"))

    def test_other_rate_shapes(self):
        self.assertIsNone(minimum_reads(Rates(D("2"), D("3"), D("2"))))
        self.assertEqual(minimum_reads(Rates(D("2"), D("1"), D("3"))), 0)
        self.assertEqual(minimum_reads(Rates(D("2"), D("2"), D("1"))), 1)

    def test_invalid_input_fails_early(self):
        with self.assertRaises(ValueError):
            compare(self.rates, 100_000, 0, 1, 0)
        with self.assertRaises(ValueError):
            Rates(D("NaN"), D("1"), D("1"))

    def test_cli_matches_sample(self):
        run = subprocess.run([sys.executable, "-B", str(ROOT / "lab.py")],
                             cwd=ROOT.parent, capture_output=True, text=True, check=True)
        self.assertEqual(run.stdout, (ROOT / "sample-output.txt").read_text())


if __name__ == "__main__":
    unittest.main()

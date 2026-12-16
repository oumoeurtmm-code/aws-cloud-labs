from decimal import Decimal as D
from pathlib import Path
import subprocess
import sys
import unittest

from lab import compare, SCENARIOS


class SavingsTest(unittest.TestCase):
    def test_same_usage_different_cost(self):
        steady, burst = (compare(h, D(".50")) for h in SCENARIOS.values())
        self.assertEqual(steady[:2], burst[:2])
        self.assertEqual(steady[2:], (D("2"), D("2"), D("0")))
        self.assertEqual(burst[2:], (D("4"), D("1"), D("1")))

    def test_overcommit_can_lose(self):
        _, baseline, plan, _, unused = compare(SCENARIOS["Bursty"], D("1.25"))
        self.assertEqual((baseline, plan, unused), (D("4"), D("5"), D("3")))

    def test_zero_usage_and_zero_commitment(self):
        self.assertEqual(compare((0, 0), D(".55"))[2:], (D("1.10"), D("0"), D("1.10")))
        self.assertEqual(compare((3, 0), D("0"))[1:3], (D("3"), D("3")))

    def test_invalid_input(self):
        for args in [((0,), D("NaN")), ((1,), D("-1")), ((-1,), D("0")), ((1.5,), D("0"))]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                compare(*args)

    def test_cli_matches_sample(self):
        run = subprocess.run([sys.executable, "-B", "lab.py"], capture_output=True, text=True, check=True)
        self.assertEqual(run.stdout, Path("sample-output.txt").read_text())


if __name__ == "__main__":
    unittest.main()

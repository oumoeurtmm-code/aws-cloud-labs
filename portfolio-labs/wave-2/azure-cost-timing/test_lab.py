from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lab import FIXTURE, compare, load_rows


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.rows = load_rows(FIXTURE)

    def test_purchase_month(self):
        self.assertEqual(compare(self.rows)[0], ("2026-01", 145000, 35000))

    def test_term_totals(self):
        result = compare(self.rows)
        self.assertEqual([sum(r[1] for r in result), sum(r[2] for r in result)],
                         [420000, 420000])

    def test_duplicate_month_rejected(self):
        with self.assertRaisesRegex(ValueError, "consecutive"):
            compare([self.rows[0], self.rows[0], *self.rows[2:]])

    def test_wrong_scope_rejected(self):
        row = self.rows[-1]
        with self.assertRaisesRegex(ValueError, "one scope"):
            compare([*self.rows[:-1], (row[0], "other", *row[2:])])

    def test_bad_amortization_rejected(self):
        with self.assertRaisesRegex(ValueError, "do not tie"):
            compare([*self.rows[:-1], (*self.rows[-1][:-1], 9999)])

    def test_cli_matches_sample_from_another_directory(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as temp:
            run = subprocess.run([sys.executable, str(root / "lab.py")],
                                 cwd=temp, capture_output=True, text=True, check=True)
        self.assertEqual(run.stdout, (root / "sample-output.txt").read_text(encoding="utf-8"))

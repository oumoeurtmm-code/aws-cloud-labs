from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lab import ROOT, allocate


class AllocationTests(unittest.TestCase):
    def check_modified(self, transform):
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "billing.csv"
            path.write_text(transform((ROOT / "billing.csv").read_text()), encoding="utf-8")
            return allocate(path)

    def test_demo_report_matches_golden(self):
        run = subprocess.run([sys.executable, str(ROOT / "lab.py")],
                             cwd=ROOT.parent, capture_output=True, text=True, check=True)
        self.assertEqual(run.stdout, (ROOT / "sample-output.md").read_text())

    def test_integer_reconciliation_and_missing_owner(self):
        invoice, bill, rows = allocate(ROOT / "billing.csv")
        self.assertEqual(invoice, "DEMO-001")
        self.assertEqual(bill, 51751)
        self.assertEqual(sum(d + s for _, _, d, s in rows), bill)
        self.assertEqual(sum(r[3] for r in rows), 10001)
        self.assertIn(("Platform", 50, 18500, 5001), rows)
        self.assertIn(("Unallocated", 5, 3250, 500), rows)

    def test_direct_credit_retains_sign(self):
        _, bill, rows = self.check_modified(lambda s: s.replace("Platform,18500", "Platform,-18500"))
        self.assertEqual(bill, 14751)
        self.assertIn(("Platform", 50, -18500, 5001), rows)

    def test_tied_remainders_have_stable_winner(self):
        def edit(s):
            for units in (50, 30, 15, 5):
                s = s.replace(f",0,{units}\n", ",0,25\n")
            return s
        _, _, rows = self.check_modified(edit)
        self.assertEqual([(row[0], row[3]) for row in rows],
                         [("Platform", 2501), ("Product", 2500), ("Support", 2500),
                          ("Unallocated", 2500)])

    def test_duplicates_stop(self):
        with self.assertRaisesRegex(ValueError, "unique line IDs"):
            self.check_modified(lambda s: s + s.splitlines()[1] + "\n")

    def test_missing_usage_stops_instead_of_reassigning(self):
        with self.assertRaisesRegex(ValueError, "positive usage"):
            self.check_modified(lambda s: "\n".join(line for line in s.splitlines() if ",usage," not in line) + "\n")


if __name__ == "__main__":
    unittest.main()

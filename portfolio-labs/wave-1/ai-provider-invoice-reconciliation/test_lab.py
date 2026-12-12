from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import lab

HERE = Path(__file__).resolve().parent


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.invoice = Path(self.scratch.name) / "invoice.csv"
        self.requests = Path(self.scratch.name) / "requests.csv"
        self.invoice.write_bytes((lab.BASE / "invoice.csv").read_bytes())
        self.requests.write_bytes((lab.BASE / "requests.csv").read_bytes())

    def test_cli_matches_golden_report_from_other_directory(self):
        result = subprocess.run([sys.executable, "-B", str(HERE / "lab.py")],
                                cwd=self.scratch.name, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (HERE / "sample-output.txt").read_text(encoding="utf-8"))

    def test_amounts_and_unassigned_kept_separate(self):
        _, rows, teams, retries, shared, credit, net, total = lab.reconcile(self.invoice, self.requests)
        self.assertEqual(rows[0], ("input", 410, 400, 10, True))
        self.assertEqual(dict(teams), {"Docs": 550, "Support": 350, "Unassigned": 110})
        self.assertEqual((retries, shared, credit, net, total), (210, 200, -100, 10, 1120))

    def test_offsetting_variances_are_not_reconciled(self):
        self.invoice.write_text(self.invoice.read_text().replace("usage,610", "usage,600"))
        result = subprocess.run([sys.executable, "-B", str(HERE / "lab.py"),
                                 "--invoice", str(self.invoice), "--requests", str(self.requests)],
                                capture_output=True, text=True)
        self.assertIn("unexplained net=+0", result.stdout)
        self.assertIn("UNRECONCILED", result.stdout)

    def test_duplicate_request_charge_rejected(self):
        line = self.requests.read_text().splitlines()[-1]
        with self.requests.open("a") as stream:
            stream.write(line + "\n")
        with self.assertRaisesRegex(ValueError, "Duplicate attempt"):
            lab.reconcile(self.invoice, self.requests)

    def test_cross_period_telemetry_rejected(self):
        self.requests.write_text(self.requests.read_text().replace("2026-11", "2026-12", 1))
        with self.assertRaisesRegex(ValueError, "outside invoice scope"):
            lab.reconcile(self.invoice, self.requests)

    def test_shared_charge_cannot_be_disguised_as_request(self):
        with self.requests.open("a") as stream:
            stream.write("2026-11,DemoAI,r3,1,,gateway,200\n")
        with self.assertRaisesRegex(ValueError, "Non-request item"):
            lab.reconcile(self.invoice, self.requests)


if __name__ == "__main__":
    unittest.main()

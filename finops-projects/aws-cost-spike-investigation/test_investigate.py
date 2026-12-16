"""Offline check of the actual command a reviewer runs."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class LabTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.scratch = Path(self.tmp.name)
        self.detail = (ROOT / "data/detail.csv").read_text()
        self.controls = (ROOT / "data/control_totals.csv").read_text()

    def run_case(self, detail=None, controls=None):
        paths = ["detail.csv", "control_totals.csv"]
        for name, contents in zip(paths, (detail or self.detail, controls or self.controls)):
            (self.scratch / name).write_text(contents, encoding="utf-8")
        return subprocess.run([sys.executable, str(ROOT / "investigate.py"),
                               "--detail", paths[0], "--controls", paths[1]],
                              cwd=self.scratch, capture_output=True, text=True)

    def test_default_run_from_other_directory_matches_sample(self):
        r = subprocess.run([sys.executable, str(ROOT / "investigate.py")],
                           cwd=self.scratch, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, (ROOT / "sample-output.md").read_text())
        self.assertIn("Volume +375.00 USD; rate -175.00 USD; net +200.00 USD", r.stdout)
        self.assertIn("lines missing an owner: $40.00 to $80.00", r.stdout)

    def test_duplicate_rejected_even_if_control_changed(self):
        duplicate = self.detail.splitlines()[-1]
        r = self.run_case(detail=self.detail + duplicate + "\n",
                          controls=self.controls.replace("1300.00", "1660.00"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("Duplicate detail", r.stderr)
        self.assertFalse(r.stdout)

    def test_missing_line_blocks_report(self):
        detail = "".join(row for row in self.detail.splitlines(keepends=True)
                         if not (row.startswith("2026-10") and "storage-review" in row))
        r = self.run_case(detail)
        self.assertEqual(r.returncode, 2)
        self.assertIn("$80.00", r.stderr)
        self.assertFalse(r.stdout)

    def test_signed_credit_visible_and_not_an_ownership_exception(self):
        r = self.run_case(self.detail + "2026-10,DEMO-ACCOUNT,USD,adjustment,Credits,,,,,-25.00\n",
                          self.controls.replace("1300.00", "1275.00"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("+275.00 USD (+27.5%)", r.stdout)
        self.assertIn("| Credits | 0.00 | -25.00 | -25.00 |", r.stdout)
        self.assertIn("lines missing an owner: $40.00 to $80.00", r.stdout)

    def test_incompatible_meter_not_attributed(self):
        r = self.run_case(self.detail.replace("1750,instance_hour", "1750,instance_minute"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("No comparable metered lines", r.stdout)
        self.assertIn("+300.00 USD", r.stdout)

    def test_control_scope_rejects_second_account(self):
        r = self.run_case(controls=self.controls.replace("10,DEMO-ACCOUNT", "10,OTHER"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("one account and currency", r.stderr)

    def test_meter_extended_cost_must_tie(self):
        r = self.run_case(self.detail.replace("1750,instance_hour,0.40", "1750,instance_hour,0.41"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("Meter does not tie", r.stderr)

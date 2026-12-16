import json
from pathlib import Path
import subprocess
import sys
import unittest

from lab import examine

HERE = Path(__file__).resolve().parent


class BaselineReviewTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((HERE / "evidence.json").read_text(encoding="utf-8"))

    def results(self):
        return {key: status for key, _, status, *_ in examine(self.doc)}

    def test_cli_matches_sample(self):
        result = subprocess.check_output([sys.executable, "-B", str(HERE / "lab.py")],
                                         text=True, cwd=HERE.parent)
        self.assertEqual(result, (HERE / "sample-output.txt").read_text(encoding="utf-8"))

    def test_baseline_exposes_three_distinct_dispositions(self):
        self.assertEqual(self.results(), {"LAB-01": "FAIL", "LAB-02": "PASS", "LAB-03": "UNKNOWN"})

    def test_partial_admin_roster_cannot_pass(self):
        self.doc["privileged_roster"]["complete"] = False
        self.assertEqual(self.results()["LAB-02"], "UNKNOWN")

    def test_report_only_is_not_enforced(self):
        self.doc["legacy_auth"]["state"] = "enforced"
        self.assertEqual(self.results()["LAB-01"], "PASS")
        self.doc["legacy_auth"]["blocks_legacy_clients"] = False
        self.assertEqual(self.results()["LAB-01"], "FAIL")

    def test_uncovered_admin_fails(self):
        self.doc["privileged_mfa"]["covered_admins"].pop()
        self.assertEqual(self.results()["LAB-02"], "FAIL")

    def test_unknown_and_explicitly_out_of_scope_are_distinct(self):
        del self.doc["review"]["emergency_access_review_in_scope"]
        self.assertEqual(self.results()["LAB-03"], "UNKNOWN")
        self.doc["review"]["emergency_access_review_in_scope"] = False
        self.assertEqual(self.results()["LAB-03"], "NOT_APPLICABLE")

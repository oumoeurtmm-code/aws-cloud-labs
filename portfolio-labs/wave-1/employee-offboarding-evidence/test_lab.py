import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from lab import SOURCE, assess


class OffboardingEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SOURCE.read_text(encoding="utf-8"))

    def statuses(self):
        return {system: status for system, status, _ in assess(self.data)[1]}

    def test_default_covers_three_systems_and_one_exception(self):
        self.assertEqual(self.statuses(), {
            "Entra": "VERIFIED_IN_WINDOW", "VPN": "VERIFIED_IN_WINDOW", "SaaS": "EVIDENCE_EXCEPTION",
        })

    def test_unrelated_identity_cannot_close_exception(self):
        self.data["events"].append({
            **self.data["events"][-1], "id": "SAAS-402", "outcome": "success",
            "identity": "employee-999",
        })
        self.assertEqual(self.statuses()["SaaS"], "EVIDENCE_EXCEPTION")

    def test_success_after_sla_is_not_timely(self):
        self.data["events"].append({
            **self.data["events"][-1], "id": "SAAS-402", "outcome": "success",
            "at_utc": "2026-10-08T16:01:00Z",
        })
        self.assertEqual(self.statuses()["SaaS"], "VERIFIED_LATE")

    def test_after_review_record_ignored(self):
        self.data["events"].append({
            **self.data["events"][-1], "id": "SAAS-402", "outcome": "success",
            "at_utc": "2026-10-08T17:01:00Z",
        })
        self.assertEqual(self.statuses()["SaaS"], "EVIDENCE_EXCEPTION")

    def test_duplicate_ids_fail_closed(self):
        self.data["events"].append(copy.deepcopy(self.data["events"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            assess(self.data)

    def test_entry_point_matches_sample(self):
        runtime = subprocess.run(
            [sys.executable, str(SOURCE.with_name("lab.py"))],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(runtime.stdout, Path(SOURCE.with_name("sample-output.txt")).read_text(encoding="utf-8"))

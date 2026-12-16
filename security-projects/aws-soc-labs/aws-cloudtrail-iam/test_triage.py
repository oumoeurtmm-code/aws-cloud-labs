import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import triage

ROOT = Path(__file__).resolve().parent

class TriageTests(unittest.TestCase):
    def setUp(self):
        self.records = json.loads((ROOT / "fixtures/cloudtrail.json").read_text())["Records"]
        self.tickets = triage.read_tickets(ROOT / "fixtures/change_tickets.csv")

    def test_cli_matches_reviewed_output_from_any_directory(self):
        with tempfile.TemporaryDirectory() as path:
            result = subprocess.run([sys.executable, str(ROOT / "triage.py")],
                                    cwd=path, capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout, (ROOT / "sample-output.txt").read_text())
        self.assertIn("CLOSE_EXPECTED_CHANGE | API: no error recorded | Approval: CHG-714", result.stdout)
        self.assertIn("ESCALATE_FOR_VALIDATION", result.stdout)

    def test_pending_ticket_does_not_supply_approval(self):
        second = triage.triage(self.records, self.tickets)[1]
        self.assertEqual(second[-1], "no matching approved change")

    def test_right_role_wrong_time_does_not_match(self):
        self.records[1]["eventTime"] = self.tickets[0]["ends_at"]
        self.assertEqual(triage.triage(self.records, self.tickets)[0][-3], "ESCALATE_FOR_VALIDATION")

    def test_recorded_error_is_not_success_even_with_matching_ticket(self):
        self.records[1]["errorCode"] = "AccessDenied"
        self.assertEqual(triage.triage(self.records, self.tickets)[0][-3], "REVIEW_FAILED_ATTEMPT")

    def test_duplicate_event_rejected(self):
        self.records.append(copy.deepcopy(self.records[0]))
        with self.assertRaisesRegex(ValueError, "duplicate IAM event"):
            triage.triage(self.records, self.tickets)

    def test_missing_session_is_visible_not_silently_closed(self):
        del self.records[1]["userIdentity"]["arn"]
        self.assertEqual(triage.triage(self.records, self.tickets)[0][-3], "ESCALATE_INCOMPLETE_EVIDENCE")

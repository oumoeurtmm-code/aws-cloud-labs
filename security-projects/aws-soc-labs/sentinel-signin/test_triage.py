import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from triage import DEFAULT, analyze


class SignInTriageTest(unittest.TestCase):
    def setUp(self):
        self.expected, self.unexplained = json.loads(DEFAULT.read_text(encoding="utf-8"))

    def test_cli_matches_sample(self):
        lab = Path(__file__).resolve().parent
        result = subprocess.run([sys.executable, "-B", str(lab / "triage.py")],
                                cwd=lab.parent, capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout, (lab / "sample-output.txt").read_text(encoding="utf-8"))

    def test_successful_mfa_is_not_a_close_signal(self):
        self.assertIn("ESCALATE", analyze(self.unexplained))
        self.assertEqual(self.unexplained["events"][1]["mfa"], "satisfied")

    def test_ip_match_with_wrong_device_does_not_close(self):
        edited = copy.deepcopy(self.expected)
        edited["vpn_records"][0]["device_id"] = "OTHER"
        self.assertIn("ESCALATE", analyze(edited))

    def test_expired_vpn_session_does_not_close(self):
        edited = copy.deepcopy(self.expected)
        edited["vpn_records"][0]["end_utc"] = "2026-09-14T15:02:00Z"
        self.assertIn("ESCALATE", analyze(edited))

    def test_unverified_confirmation_does_not_close(self):
        edited = copy.deepcopy(self.expected)
        edited["confirmation"]["authorized_channel"] = False
        self.assertIn("ESCALATE", analyze(edited))

    def test_duplicate_event_rejected(self):
        self.expected["events"].append(self.expected["events"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate event ID"):
            analyze(self.expected)


if __name__ == "__main__":
    unittest.main()

"""Replay two synthetic sign-in tickets. These rules are not a production policy."""
import argparse
from datetime import datetime
import json
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "data" / "cases.json"


def utc(value):
    if not value.endswith("Z"):
        raise ValueError("Expected a UTC timestamp ending in Z")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def analyze(case):
    events = sorted(case["events"], key=lambda e: (utc(e["utc"]), e["id"]))
    if len({e["id"] for e in events}) != len(events):
        raise ValueError("Duplicate event ID")
    if len({e["user"] for e in events}) != 1:
        raise ValueError("Expected a single user per case")
    successes = [e for e in events if e["result"] == "success"]
    if len(successes) != 1:
        raise ValueError("Expected one target successful sign-in in this exercise")
    target = successes[0]
    matches = [
        vpn["id"] for vpn in case["vpn_records"]
        if vpn["approved"] is True and bool(target["device_id"])
        and (vpn["user"], vpn["device_id"], vpn["egress_ip"])
        == (target["user"], target["device_id"], target["ip"])
        and utc(vpn["start_utc"]) <= utc(target["utc"]) < utc(vpn["end_utc"])
    ]
    confirm = case.get("confirmation") or {}
    verified = (
        confirm.get("authorized_channel") is True
        and confirm.get("user") == target["user"]
        and confirm.get("event_id") == target["id"]
    )
    recognized = verified and confirm.get("decision") == "recognized"
    decision = "CLOSE: expected activity" if (
        bool(matches) and recognized and target["managed"] is True
    ) else "ESCALATE: sign-in needs investigation"
    managed = {True: "yes", False: "no", None: "unknown"}[target["managed"]]
    overview = [
        f"{case['id']} | {decision}",
        f"Target {target['id']}: {target['user']} / {target['app']} / {target['utc']}",
        f"Approved VPN event: {', '.join(sorted(matches)) or 'no matching record supplied'}",
        f"Device managed: {managed}",
        f"User confirmation: {confirm.get('decision') + ' (' + confirm['id'] + ')' if verified else 'not verified'}",
        f"MFA status: {target['mfa']} (context only; does not prove user intent)",
        "Timeline (UTC):",
        *[f"  {e['utc']} {e['id']} {e['result']} [{e['ip']}]" for e in events],
        "Next: " + (
            "Document corroboration and close this alert; no wider compromise conclusion."
            if decision.startswith("CLOSE")
            else "Preserve records and hand off to identity response for session and app-activity review."
        ),
    ]
    return "\n".join(overview)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT)
    parser.add_argument("--case", help="Limit output to the named case")
    args = parser.parse_args()
    try:
        cases = json.loads(args.data.read_text(encoding="utf-8-sig"))
        if not isinstance(cases, list):
            raise ValueError("Expected a list of cases")
        ids = [case["id"] for case in cases]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate case ID")
        selected = [c for c in cases if args.case is None or c["id"] == args.case]
        if not selected:
            raise ValueError("Case not found")
        reports = [analyze(case) for case in selected]
        print("\n\n".join(reports))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.exit(2, f"Unable to replay cases: {exc}\n")


if __name__ == "__main__":
    main()

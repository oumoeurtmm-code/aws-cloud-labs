"""Read-only triage of an intentionally small, synthetic CloudTrail fixture."""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ("account", "event_name", "session_arn", "target_role", "policy_arn")
TICKET_FIELDS = {"ticket", "status", "starts_at", "ends_at", *FIELDS}


def utc(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("expected a timestamp ending with Z (UTC)")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def read_tickets(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if set(reader.fieldnames or []) != TICKET_FIELDS or len(reader.fieldnames) != len(TICKET_FIELDS):
            raise ValueError("invalid change ticket header")
        tickets = list(reader)
    ids = set()
    for ticket in tickets:
        if None in ticket or any(not value for value in ticket.values()):
            raise ValueError("missing or extra change ticket values")
        if ticket["ticket"] in ids:
            raise ValueError("duplicate change ticket")
        ids.add(ticket["ticket"])
        start, end = utc(ticket["starts_at"]), utc(ticket["ends_at"])
        if start >= end:
            raise ValueError("invalid change approval window")
    return tickets


def triage(events, tickets):
    reports, seen = [], set()
    for event in events:
        if (event.get("eventSource"), event.get("eventName")) != (
            "iam.amazonaws.com", "AttachRolePolicy"
        ):
            continue
        event_id = event["eventID"]
        if not event_id or event_id in seen:
            raise ValueError("missing or duplicate IAM event ID")
        seen.add(event_id)
        identity = event.get("userIdentity") or {}
        session = identity.get("arn")
        issuer = ((identity.get("sessionContext") or {}).get("sessionIssuer") or {}).get("arn")
        params = event.get("requestParameters") or {}
        when = utc(event["eventTime"])
        values = (
            event.get("recipientAccountId"), event["eventName"],
            session, params.get("roleName"), params.get("policyArn"),
        )
        # A missing response body is normal for this IAM call; it is not a failure signal.
        if event.get("errorCode") or event.get("errorMessage"):
            api, decision, approval = "error recorded", "REVIEW_FAILED_ATTEMPT", "not evaluated"
        elif not issuer or not all(values):
            api, decision, approval = "no error recorded", "ESCALATE_INCOMPLETE_EVIDENCE", "cannot validate"
        else:
            api = "no error recorded"
            matches = [
                t for t in tickets if t["status"] == "approved"
                and tuple(t[key] for key in FIELDS) == values
                and utc(t["starts_at"]) <= when < utc(t["ends_at"])
            ]
            approved = len(matches) == 1
            decision = "CLOSE_EXPECTED_CHANGE" if approved else "ESCALATE_FOR_VALIDATION"
            approval = (matches[0]["ticket"] if approved
                        else "no matching approved change" if not matches
                        else "multiple matching approvals; resolve ambiguity")
        reports.append((event["eventTime"], event_id, session or "(missing)",
                        issuer or "(missing)", params.get("roleName") or "(missing)",
                        params.get("policyArn") or "(missing)", decision, api, approval))
    if not reports:
        raise ValueError("no in-scope IAM events found")
    return sorted(reports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, default=ROOT / "fixtures/cloudtrail.json")
    parser.add_argument("--tickets", type=Path, default=ROOT / "fixtures/change_tickets.csv")
    args = parser.parse_args()
    try:
        events = json.loads(args.events.read_text(encoding="utf-8-sig"))["Records"]
        if not isinstance(events, list):
            raise ValueError("Records must be a list")
        results = triage(events, read_tickets(args.tickets))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, csv.Error) as error:
        parser.exit(2, f"Could not read lab evidence: {error}\n")
    print("AWS IAM change triage | synthetic data | UTC")
    for time, event_id, session, issuer, role, policy, decision, api, approval in results:
        print(f"{time} {event_id}\n  Session: {session}\n  Issuer: {issuer}")
        print(f"  Target: {role} | {policy}")
        print(f"  {decision} | API: {api} | Approval: {approval}")
    print("An unmatched change warrants validation; this report does not establish compromise.")


if __name__ == "__main__":
    main()

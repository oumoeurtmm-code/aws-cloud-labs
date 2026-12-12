"""Replay a fictional offboarding evidence review without contacting any system."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

SOURCE = Path(__file__).with_name("evidence.json")
ACTIONS = {"Entra": "account_disabled", "VPN": "access_revoked", "SaaS": "access_revoked"}


def timestamp(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("Expected a UTC timestamp ending in Z")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def utc(value):
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def assess(data):
    effective = timestamp(data["effective_utc"])
    review = timestamp(data["review_utc"])
    notice = timestamp(data["notice"]["at_utc"])
    minutes = data["sla_minutes"]
    if type(minutes) is not int or minutes <= 0 or notice > effective or review < effective:
        raise ValueError("Invalid notice, effective time, review time, or SLA")
    deadline = effective + timedelta(minutes=minutes)
    if set(data["systems"]) != set(ACTIONS) or len(data["systems"]) != len(ACTIONS):
        raise ValueError("Required system list must match the lab policy")
    ids = [event["id"] for event in data["events"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate event ID")
    rows = []
    for system in data["systems"]:
        candidates = []
        for event in data["events"]:
            at = timestamp(event["at_utc"])
            if (event["identity"] == data["identity"] and event["system"] == system
                    and event["action"] == ACTIONS[system] and effective <= at <= review):
                candidates.append((at, event["id"], event["outcome"]))
        candidates.sort()
        latest = candidates[-1] if candidates else None
        if latest and latest[2] == "success":
            result = "VERIFIED_IN_WINDOW" if latest[0] <= deadline else "VERIFIED_LATE"
        elif review < deadline:
            result = "PENDING_EVIDENCE"
        else:
            result = "EVIDENCE_EXCEPTION"
        rows.append((system, result, latest))
    return deadline, rows


def report(data):
    deadline, rows = assess(data)
    lines = [
        f'{data["case"]} | synthetic offboarding review | {data["identity"]}',
        f'HR notice: {data["notice"]["id"]} at {data["notice"]["at_utc"]}',
        f'Effective: {data["effective_utc"]} | evidence due: {utc(deadline)} | as of: {data["review_utc"]}',
    ]
    for system, status, event in rows:
        proof = f"{event[1]} | {event[2]} at {utc(event[0])}" if event else "no qualifying event"
        lines.append(f"{system}: {status} | {proof}")
    for system, status, _ in rows:
        if status in {"EVIDENCE_EXCEPTION", "VERIFIED_LATE"}:
            next_step = ("confirm access state and provide approved revocation evidence"
                         if status == "EVIDENCE_EXCEPTION" else "record cause of delay and attach completion evidence")
            ticket_type = "missing successful revocation evidence" if status == "EVIDENCE_EXCEPTION" else "late completion"
            lines.append(f"PROPOSED TICKET (not submitted) | owner: {system} access owner | "
                         f"{ticket_type}; {next_step}.")
    lines.append("Missing success evidence does not prove that access remains active.")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(json.loads(SOURCE.read_text(encoding="utf-8"))))

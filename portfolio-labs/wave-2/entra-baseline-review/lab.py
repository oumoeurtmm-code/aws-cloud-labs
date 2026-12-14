"""Review selected illustrative Entra checks using synthetic evidence only."""
import argparse
from datetime import date
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

CHECKS = (
    ("LAB-01", "Legacy authentication block", "conditional_access_in_scope",
     "Identity policy owner", "Provide the enabled policy, included client types, scope, and exclusions."),
    ("LAB-02", "Privileged phishing-resistant MFA", "privileged_interactive_review_in_scope",
     "Privileged access owner", "Provide the effective policy scope and a complete privileged role roster."),
    ("LAB-03", "Emergency access evidence", "emergency_access_review_in_scope",
     "Identity governance owner", "Provide a dated emergency-access review/test record and owner sign-off."),
)


def object_at(doc, key):
    value = doc.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object")
    return value


def usable_id(value):
    return isinstance(value, str) and bool(value.strip())


def legacy(doc):
    record = object_at(doc, "legacy_auth")
    ref = record.get("id")
    if not usable_id(ref):
        return "UNKNOWN", "No policy evidence ID."
    state = record.get("state")
    if state in ("report_only", "disabled"):
        return "FAIL", f"{ref} is {state}; it does not enforce a block."
    scope = [record.get(k) for k in ("blocks_legacy_clients", "all_in_scope_identities", "all_in_scope_resources")]
    if state != "enforced" or any(type(x) is not bool for x in scope):
        return "UNKNOWN", f"{ref} has incomplete state or scope evidence."
    if not all(scope):
        return "FAIL", f"{ref} does not block all declared legacy clients, identities, and resources."
    return "PASS", f"{ref} shows enforcement across the declared lab scope."


def privileged(doc):
    record, roster = (object_at(doc, k) for k in ("privileged_mfa", "privileged_roster"))
    refs = [record.get("id"), roster.get("id")]
    if not all(usable_id(x) for x in refs):
        return "UNKNOWN", "Policy or role roster evidence ID is missing."
    admins, covered = roster.get("active_interactive_admins"), record.get("covered_admins")
    if roster.get("complete") is not True or not isinstance(admins, list) or not admins:
        return "UNKNOWN", f"{refs[1]} does not establish the full nonempty review population."
    if not isinstance(covered, list) or not all(usable_id(x) for x in admins + covered):
        return "UNKNOWN", "Effective administrator coverage is missing or malformed."
    scope, state, strength = (record.get(k) for k in ("all_in_scope_resources", "state", "strength"))
    if type(scope) is not bool or state not in ("enforced", "report_only", "disabled") or strength not in ("phishing_resistant", "other"):
        return "UNKNOWN", f"{refs[0]} has incomplete enforcement, strength, or resource evidence."
    missing = sorted(set(admins) - set(covered))
    if missing:
        return "FAIL", f"{refs[0]} does not cover: {', '.join(missing)}."
    if not scope or state != "enforced" or strength != "phishing_resistant":
        return "FAIL", f"{refs[0]} does not enforce the required lab setting across the declared scope."
    return "PASS", f"{refs[0]} covers the complete fictional admin roster in {refs[1]}."


def emergency(doc):
    record = object_at(doc, "emergency_access")
    a, b = record.get("inventory_id"), record.get("review_evidence_id")
    if not usable_id(a) or not usable_id(b):
        return "UNKNOWN", "Inventory alone does not show a completed review/test."
    if record.get("review_outcome") == "satisfactory":
        return "PASS", f"{a} and {b} corroborate the documented review result."
    if record.get("review_outcome") == "unsatisfactory":
        return "FAIL", f"{b} records an unsatisfactory review result."
    return "UNKNOWN", f"{b} does not establish the review outcome."


def examine(doc):
    tenant = doc.get("tenant")
    if not isinstance(tenant, str) or not tenant.startswith("demo-"):
        raise ValueError("Only synthetic demo tenants are accepted")
    date.fromisoformat(doc["as_of"])
    review = object_at(doc, "review")
    report = []
    for (key, label, scope, owner, action), check in zip(CHECKS, (legacy, privileged, emergency)):
        applicable = review.get(scope)
        if applicable is False:
            status, reason = "NOT_APPLICABLE", "Excluded by the declared exercise scope; verify rationale in a real review."
        elif applicable is not True:
            status, reason = "UNKNOWN", "Applicability was not established."
        else:
            status, reason = check(doc)
        report.append((key, label, status, reason, owner, action))
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--evidence", type=Path, default=HERE / "evidence.json")
    args = cli.parse_args()
    try:
        doc = json.loads(args.evidence.read_text(encoding="utf-8"))
        if not isinstance(doc, dict):
            raise ValueError("Evidence must be an object")
        result = examine(doc)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        cli.exit(2, f"Review stopped: {exc}\n")
    print(f"Illustrative Entra evidence review | {doc['tenant']} | {doc['as_of']}")
    print("Synthetic records only; not an assessment of CISA SCuBA compliance.")
    for key, label, status, reason, owner, action in result:
        print(f"{key} | {status} | {label}: {reason}")
        if status in ("FAIL", "UNKNOWN"):
            print(f"  Follow-up ({owner}): {action}")


if __name__ == "__main__":
    main()

"""Reconcile synthetic AI invoice charges to request-attempt telemetry."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent / "data"


def read_rows(path, columns):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != tuple(columns.split(",")):
            raise ValueError(f"{path.name}: unexpected header")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: invalid row at line {reader.line_num}")
            yield {k: v.strip() for k, v in row.items()}


def reconcile(invoice, requests):
    charges = {}
    usage = defaultdict(int)
    teams = defaultdict(int)
    seen = set()
    retries = shared = credits = 0
    scope = None
    for row in read_rows(invoice, "period,provider,sku,type,cents"):
        key = row["period"], row["provider"]
        if not all(key) or (scope is not None and key != scope):
            raise ValueError("Expected one invoice period and provider")
        scope = key
        sku, kind, amount = row["sku"], row["type"], int(row["cents"])
        if not sku or kind not in {"usage", "shared", "credit"}:
            raise ValueError("Unknown invoice line type or blank SKU")
        if (kind == "credit" and amount >= 0) or (kind != "credit" and amount < 0):
            raise ValueError("Invalid invoice sign")
        if sku in charges:
            raise ValueError(f"Duplicate invoice SKU: {sku}")
        charges[sku] = (kind, amount)
        if kind == "shared":
            shared += amount
        elif kind == "credit":
            credits += amount
    if scope is None:
        raise ValueError("No invoice lines")
    for row in read_rows(requests, "period,provider,request_id,attempt,team,sku,cents"):
        if (row["period"], row["provider"]) != scope:
            raise ValueError("Telemetry is outside invoice scope")
        attempt, amount = int(row["attempt"]), int(row["cents"])
        sku, req = row["sku"], row["request_id"]
        key = req, attempt, sku
        if attempt < 1 or amount < 0 or not sku or not req:
            raise ValueError("Invalid telemetry fields")
        if key in seen:
            raise ValueError(f"Duplicate attempt/SKU: {key}")
        seen.add(key)
        if sku in charges and charges[sku][0] != "usage":
            raise ValueError("Non-request item cannot appear in telemetry")
        usage[sku] += amount
        teams[row["team"] or "Unassigned"] += amount
        if attempt > 1:
            retries += amount
    rows = []
    for sku in sorted(set(usage) | {s for s, (k, _) in charges.items() if k == "usage"}):
        billed = charges.get(sku, ("usage", 0))[1]
        tracked = usage[sku]
        rows.append((sku, billed, tracked, billed - tracked, sku in charges))
    invoice_total = sum(amount for _, amount in charges.values())
    telemetry_total = sum(usage.values())
    net = sum(r[3] for r in rows)
    assert invoice_total == telemetry_total + shared + credits + net
    return scope, rows, sorted(teams.items()), retries, shared, credits, net, invoice_total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--invoice", type=Path, default=BASE / "invoice.csv")
    parser.add_argument("--requests", type=Path, default=BASE / "requests.csv")
    args = parser.parse_args()
    try:
        scope, rows, teams, retries, shared, credits, net, total = reconcile(args.invoice, args.requests)
    except (OSError, ValueError) as err:
        parser.exit(2, f"Reconciliation stopped: {err}\n")
    print("Synthetic invoice reconciliation |", " | ".join(scope), "| amounts in USD cents")
    print("SKU | invoice | telemetry | invoice minus telemetry | note")
    for sku, billed, tracked, gap, found in rows:
        print(f"{sku} | {billed} | {tracked} | {gap:+d} | "
              f"{'unbilled telemetry SKU' if not found else 'investigate' if gap else 'matched'}")
    print("Tracked request costs: " + ", ".join(f"{team}={amt}" for team, amt in teams))
    print(f"Retries included in tracked costs: {retries}")
    print(f"Non-request shared={shared}; credit={credits}; unexplained net={net:+d}; invoice={total}")
    if any(row[3] or not row[4] for row in rows):
        print("UNRECONCILED: review each SKU gap before assigning costs.")
    else:
        print("MATCHED: all request SKU amounts tie; shared and credit remain separate.")


if __name__ == "__main__":
    main()

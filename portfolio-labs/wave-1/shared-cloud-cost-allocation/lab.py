"""Allocate a fictional shared cloud bill locally using SQLite."""
import argparse
import csv
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
FIELDS = ("invoice_id", "line_id", "kind", "team", "amount_cents", "usage_units")
TEAMS = {"Platform", "Product", "Support"}
LIMIT = 1_000_000_000


def load(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected CSV fields")
        data = []
        for raw in reader:
            if None in raw or any(v is None for v in raw.values()):
                raise ValueError(f"Malformed row {reader.line_num}")
            invoice, line, kind, team, cents, units = (raw[k].strip() for k in FIELDS)
            if not invoice or not line or team and team not in TEAMS:
                raise ValueError(f"Missing ID or unknown named team at row {reader.line_num}")
            cents, units = int(cents), int(units)
            valid = (
                (kind == "direct" and units == 0 and abs(cents) <= LIMIT)
                or (kind == "shared" and not team and units == 0 and 0 <= cents <= LIMIT)
                or (kind == "usage" and cents == 0 and 0 < units <= LIMIT)
            )
            if not valid:
                raise ValueError(f"Invalid line for {kind!r} at row {reader.line_num}")
            data.append((invoice, line, kind, team, cents, units))
    if len({r[0] for r in data}) != 1 or len({r[1] for r in data}) != len(data):
        raise ValueError("Expected one invoice and unique line IDs")
    if sum(r[2] == "shared" for r in data) != 1 or not any(r[2] == "usage" for r in data):
        raise ValueError("Expected one shared charge and positive usage evidence")
    if sum(r[5] for r in data) > LIMIT:
        raise ValueError("Total usage exceeds the supported demo range")
    return data


def allocate(path):
    data = load(path)
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("""CREATE TABLE billing(invoice_id TEXT, line_id TEXT PRIMARY KEY,
                     kind TEXT, team TEXT, amount_cents INTEGER, usage_units INTEGER)""")
        conn.executemany("INSERT INTO billing VALUES (?, ?, ?, ?, ?, ?)", data)
        rows = conn.execute((ROOT / "allocation.sql").read_text(encoding="utf-8")).fetchall()
    finally:
        conn.close()
    source_direct = sum(row[4] for row in data if row[2] == "direct")
    source_shared = sum(row[4] for row in data if row[2] == "shared")
    shown_direct = sum(row[2] for row in rows)
    shown_shared = sum(row[3] for row in rows)
    if (source_direct, source_shared) != (shown_direct, shown_shared):
        raise ValueError("Direct charges or shared pool did not reconcile")
    bill = source_direct + source_shared
    showback = shown_direct + shown_shared
    if bill != showback:
        raise ValueError(f"Showback does not reconcile: {bill - showback} cents")
    return data[0][0], bill, rows


def dollars(cents):
    whole, change = divmod(abs(cents), 100)
    return f"{'-' if cents < 0 else ''}${whole:,}.{change:02d}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "billing.csv")
    args = parser.parse_args()
    try:
        invoice, bill, rows = allocate(args.input)
    except (ValueError, OSError, sqlite3.Error) as e:
        parser.exit(2, f"Allocation stopped: {e}\n")
    print(f"# Shared cloud cost showback | {invoice} (synthetic)")
    print("| Team | Units | Direct | Shared | Total |")
    print("|---|---:|---:|---:|---:|")
    for team, units, direct, shared in rows:
        print(f"| {team} | {units} | {dollars(direct)} | {dollars(shared)} | {dollars(direct + shared)} |")
    print(f"\nInput bill: {dollars(bill)} | Showback: {dollars(bill)} | Difference: $0.00")
    print("Unallocated is an ownership follow-up, not savings.")


if __name__ == "__main__":
    main()

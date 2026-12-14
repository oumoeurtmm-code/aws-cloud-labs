"""Compare actual and amortized cost across a full synthetic reservation term."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path


FIXTURE = Path(__file__).resolve().parent / "data" / "costs.csv"
COLUMNS = (
    "month", "scope", "currency", "usage_cents",
    "purchase_cents", "amortized_reservation_cents",
)


def load_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError("Unexpected billing columns")
        out = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Invalid row length")
            try:
                period = date.fromisoformat(row["month"] + "-01")
                cents = tuple(int(row[key]) for key in COLUMNS[3:])
            except ValueError as exc:
                raise ValueError("Expected YYYY-MM and integer cents") from exc
            if row["month"] != period.strftime("%Y-%m") or any(n < 0 for n in cents):
                raise ValueError("Expected YYYY-MM and nonnegative cents")
            if not row["scope"].strip() or row["currency"] != "USD":
                raise ValueError("Expected a named scope and USD")
            out.append((period, row["scope"], row["currency"], *cents))
    return sorted(out)


def compare(rows):
    if len(rows) != 12 or len({(r[1], r[2]) for r in rows}) != 1:
        raise ValueError("Require all 12 months for one scope and currency")
    indexes = [r[0].year * 12 + r[0].month for r in rows]
    if indexes != list(range(indexes[0], indexes[0] + 12)):
        raise ValueError("Months must be consecutive with no duplicates")
    if rows[0][4] <= 0 or any(r[4] != 0 for r in rows[1:]):
        raise ValueError("Require one upfront purchase in the first month")
    if sum(r[5] for r in rows) != rows[0][4]:
        raise ValueError("Reservation purchase and term amortization do not tie")
    return [(period.strftime("%Y-%m"), usage + purchase, usage + amortized)
            for period, _, _, usage, purchase, amortized in rows]


def usd(cents):
    units, fraction = divmod(abs(cents), 100)
    return f"{'-' if cents < 0 else ''}${units:,}.{fraction:02d}"


def render(rows, scope):
    data = compare(rows)
    lines = [
        f"Synthetic Azure cost timing | {scope} | USD",
        "Month   | Actual    | Amortized | Actual minus amortized",
        "--------|-----------|-----------|-----------------------",
    ]
    for month, actual, amortized in data:
        lines.append(f"{month} | {usd(actual):>9} | {usd(amortized):>9} | {usd(actual - amortized)}")
    actual = sum(r[1] for r in data)
    amortized = sum(r[2] for r in data)
    lines.extend([
        f"TERM    | {usd(actual):>9} | {usd(amortized):>9} | {usd(actual - amortized)}",
        "",
        f"Purchase-month difference: {usd(data[0][1] - data[0][2])}.",
        "This difference is charge timing, not measured savings.",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=FIXTURE)
    args = parser.parse_args()
    try:
        rows = load_rows(args.input)
        print(render(rows, rows[0][1] if rows else ""))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Cost comparison stopped: {exc}\n")


if __name__ == "__main__":
    main()

"""Reconcile and explain a two-month, single-account synthetic AWS cost change."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ZERO = Decimal(0)
KEYS = ("month", "account", "currency")
DETAIL = KEYS + ("line_id", "service", "owner", "quantity", "unit", "rate_usd", "cost_usd")
CONTROL = KEYS + ("finalized_in_scope_subtotal_usd",)


def number(value):
    try:
        out = Decimal(value)
    except InvalidOperation as error:
        raise ValueError(f"Invalid number: {value!r}") from error
    if not out.is_finite():
        raise ValueError("Non-finite amount")
    return out


def money(value):
    out = number(value)
    if out != out.quantize(Decimal("0.01")):
        raise ValueError(f"Expected USD cents, got {value}")
    return out


def rows(path, columns):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"{Path(path).name}: unexpected CSV header")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{Path(path).name}:{reader.line_num}: malformed row")
            clean = {key: value.strip() for key, value in row.items()}
            month, account, currency = scope(clean)
            if len(month) != 7 or date.fromisoformat(month + "-01").isoformat()[:7] != month:
                raise ValueError("Expected month in YYYY-MM format")
            if not account or currency != "USD":
                raise ValueError("Expected a named account and USD")
            yield clean


def scope(row):
    return tuple(row[key] for key in KEYS)


def investigate(detail, controls):
    totals = {}
    for row in rows(controls, CONTROL):
        key = scope(row)
        if key in totals:
            raise ValueError(f"Duplicate control for {key}")
        totals[key] = money(row[CONTROL[-1]])
    keys = sorted(totals)
    if len(keys) != 2 or keys[0][1:] != keys[1][1:]:
        raise ValueError("Expected two different months for one account and currency")
    old, new = keys
    entries = {key: {} for key in keys}
    for row in rows(detail, DETAIL):
        key, line = scope(row), row["line_id"]
        if key not in entries:
            raise ValueError(f"Out-of-scope detail: {key}")
        if not line or not row["service"]:
            raise ValueError("Detail needs a line ID and service")
        if line in entries[key]:
            raise ValueError(f"Duplicate detail: {key[0]} / {line}")
        cost = money(row["cost_usd"])
        meter = tuple(row[k] for k in ("quantity", "unit", "rate_usd"))
        quantity = rate = None
        if any(meter):
            if not all(meter):
                raise ValueError(f"Incomplete meter: {line}")
            quantity, rate = number(meter[0]), number(meter[2])
            if quantity < 0 or rate < 0 or quantity * rate != cost:
                raise ValueError(f"Meter does not tie to cost: {line}")
        entries[key][line] = (row["service"], row["owner"], cost, quantity, meter[1], rate)

    service = {}
    unowned = {}
    for key in keys:
        if not entries[key]:
            raise ValueError(f"No detail rows for {key[0]}")
        actual = sum((line[2] for line in entries[key].values()), ZERO)
        if actual != totals[key]:
            raise ValueError(f"{key[0]} failed reconciliation: control minus detail = ${totals[key] - actual:,.2f}")
        service[key] = defaultdict(Decimal)
        unowned[key] = ZERO
        for category, owner, cost, *_ in entries[key].values():
            service[key][category] += cost
            if not owner and category.casefold() not in {"credit", "credits", "adjustment", "adjustments"}:
                unowned[key] += cost

    bridge = []
    for line in sorted(entries[old].keys() & entries[new].keys()):
        before, after = entries[old][line], entries[new][line]
        cat, _, _, q0, u0, r0 = before
        cat1, _, _, q1, u1, r1 = after
        if q0 is not None and q1 is not None and (cat, u0) == (cat1, u1):
            bridge.append((line, cat, u0, q0, q1, r0, r1, (q1-q0)*r0, q1*(r1-r0)))
    delta = totals[new] - totals[old]
    return old, new, totals, service, unowned, bridge, delta


def render(result):
    old, new, totals, service, unowned, bridge, delta = result
    pct = f" ({delta / totals[old]:+.1%})" if totals[old] > 0 else ""
    output = [
        "# AWS cost spike investigation",
        "",
        "Synthetic demo. In-scope USD subtotals, not full invoices.",
        "",
        f"Both months reconcile to controls ($0.00 residual each).",
        f"Net: ${totals[old]:,.2f} to ${totals[new]:,.2f}; change {delta:+,.2f} USD{pct}.",
        "",
        f"| Service | {old[0]} USD | {new[0]} USD | Change USD |",
        "|---|---:|---:|---:|",
    ]
    categories = service[old].keys() | service[new].keys()
    for cat in sorted(categories, key=lambda c: (-abs(service[new][c]-service[old][c]), c)):
        a, b = service[old][cat], service[new][cat]
        output.append(f"| {cat} | {a:,.2f} | {b:,.2f} | {b-a:+,.2f} |")
    output.extend(["", "## Matched meter breakdown"])
    if not bridge:
        output.append("No comparable metered lines. Do not infer rate or volume effects.")
    for line, cat, unit, q0, q1, r0, r1, usage, rate in bridge:
        output.append(f"- {cat} ({line}): {q0:,} to {q1:,} {unit}; "
                      f"${r0} to ${r1} per unit. Volume {usage:+,.2f} USD; "
                      f"rate {rate:+,.2f} USD; net {usage+rate:+,.2f} USD.")
    output.extend(["", f"Net spend on lines missing an owner: ${unowned[old]:,.2f} to "
                  f"${unowned[new]:,.2f}. Already included in service totals; not savings.",
                  "Use the breakdown to ask the owner what changed. Billing data does not establish root cause."])
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--detail", type=Path, default=ROOT / "data/detail.csv")
    parser.add_argument("--controls", type=Path, default=ROOT / "data/control_totals.csv")
    args = parser.parse_args()
    try:
        print(render(investigate(args.detail, args.controls)))
    except (ValueError, OSError, ArithmeticError, csv.Error) as error:
        parser.exit(2, f"Investigation stopped: {error}\n")


if __name__ == "__main__":
    main()

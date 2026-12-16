"""Offline comparison on fictional $1.00 On-Demand and $0.50 plan rates."""
import argparse
from decimal import Decimal, InvalidOperation

D = Decimal
ZERO = D("0")
OD_RATE = D("1.00")
PLAN_RATE = D("0.50")
SCENARIOS = {"Steady": (1, 1, 1, 1), "Bursty": (2, 0, 2, 0)}


def compare(units_by_hour, commitment):
    """Return usage, On-Demand total, plan total, used commitment, and unused commitment."""
    if not commitment.is_finite() or commitment < ZERO:
        raise ValueError("Commitment must be a finite nonnegative number.")
    usage = 0
    plan_total = used_total = unused_total = ZERO
    for units in units_by_hour:
        if type(units) is not int or units < 0:
            raise ValueError("Each hourly usage entry must be a nonnegative integer.")
        usage += units
        used = min(commitment, units * PLAN_RATE)
        unused_total += commitment - used
        used_total += used
        uncovered_units = D(units) - used / PLAN_RATE
        plan_total += commitment + uncovered_units * OD_RATE
    return usage, usage * OD_RATE, plan_total, used_total, unused_total


def render(commitments):
    rows = ["Synthetic Savings Plans sensitivity; USD; four hourly windows",
            "Scenario | $/hour | units | On-Demand | plan + overage | unused | savings"]
    for commitment in commitments:
        for name, hours in SCENARIOS.items():
            usage, baseline, cost, _, unused = compare(hours, commitment)
            rows.append(f"{name} | {commitment:.2f} | {usage} | {baseline:.2f} | "
                        f"{cost:.2f} | {unused:.2f} | {baseline - cost:+.2f}")
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commitment", help="Optional fictional dollars per hour, up to 2 decimals")
    args = parser.parse_args()
    if args.commitment is None:
        commitments = tuple(map(D, ("0.00", "0.25", "0.50", "0.75", "1.00", "1.25")))
    else:
        try:
            value = D(args.commitment)
            if not value.is_finite() or not ZERO <= value <= D("1000000") or value != value.quantize(D(".01")):
                raise ValueError()
        except (InvalidOperation, ValueError):
            parser.error("commitment must be finite, between 0 and 1,000,000, with cent precision")
        commitments = (value,)
    print(render(commitments))


if __name__ == "__main__":
    main()

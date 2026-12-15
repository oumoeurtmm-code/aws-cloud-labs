"""Offline, synthetic AI invoice economics. Python 3.10+, standard library only."""
import argparse
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUCKETS = ("input", "output", "cache_read", "cache_write")
FIELDS = ("invoice_number", "total_cents", "currency")
D = Decimal


def nonnegative(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected a nonnegative integer")
    return value


def breakdown(values):
    if set(values) != set(BUCKETS):
        raise ValueError("Expected all four token categories")
    return {key: nonnegative(values[key]) for key in BUCKETS}


def rounded(value):
    return int(value.quantize(D("1"), rounding=ROUND_HALF_UP))


def cents_per(amount, count):
    return str((D(amount) / count).quantize(D("0.01"), rounding=ROUND_HALF_UP)) if count else None


def labor(seconds, hourly_cents):
    return rounded(D(seconds) * hourly_cents / 3600)


def accepted(candidate, answer, fields):
    return all(key in candidate and type(candidate[key]) is type(answer[key])
               and candidate[key] == answer[key] for key in fields)


def score(config):
    n = nonnegative(config["invoice_count"])
    floor = nonnegative(config["min_acceptance_percent"])
    fields = config["required_fields"]
    if not n or not 1 <= floor <= 100 or fields != list(FIELDS):
        raise ValueError("Require a populated batch, 1–100% quality floor, and the three answer fields")
    rate = breakdown(config["rate_cents_per_million_tokens"])
    manual_seconds = nonnegative(config["manual_seconds_per_invoice"])
    hourly = nonnegative(config["labor_cents_per_hour"])
    manual = labor(n * manual_seconds, hourly)
    if set(config["strategies"]) != {"A", "B"}:
        raise ValueError("Require both comparison strategies")
    results = {}
    for model, s in config["strategies"].items():
        first = nonnegative(s["correct_first_count"])
        retries = nonnegative(s["retry_count"])
        rescued = nonnegative(s["correct_on_retry_count"])
        if first + retries > n or rescued > retries:
            raise ValueError("Inconsistent synthetic attempt counts")
        init, retry = breakdown(s["initial_tokens"]), breakdown(s["retry_tokens"])
        bill = breakdown(s["provider_invoice_cents"])
        token_totals = dict.fromkeys(BUCKETS, 0)
        pass_count = 0
        for i in range(n):
            truth = dict(zip(FIELDS, (f"INV-{i + 1:04}", 1000 + i, "USD")))
            wrong = dict(truth, total_cents=truth["total_cents"] + 1)
            candidate = truth if i < first else wrong
            for key in BUCKETS:
                token_totals[key] += init[key]
            if not accepted(candidate, truth, fields) and first <= i < first + retries:
                for key in BUCKETS:
                    token_totals[key] += retry[key]
                candidate = truth if i < first + rescued else wrong
            pass_count += accepted(candidate, truth, fields)
        tracked = {k: rounded(D(v) * rate[k] / 1_000_000) for k, v in token_totals.items()}
        variance = {k: bill[k] - tracked[k] for k in BUCKETS}
        billed = sum(bill.values())
        # The same manual-time assumption applies to a rejected invoice's fallback.
        review_seconds = n * nonnegative(s["review_seconds_per_invoice"])
        fallback_seconds = (n - pass_count) * manual_seconds
        review = labor(review_seconds, hourly)
        total = billed + labor(review_seconds + fallback_seconds, hourly)
        quality = pass_count * 100 >= floor * n
        results[model] = {
            "invoices": n, "attempts": n + retries, "retries": retries,
            "accepted_before_manual_fallback": pass_count,
            "acceptance_percent": cents_per(pass_count * 100, n),
            "token_totals": token_totals, "invoice_by_category_cents": bill,
            "reconstructed_by_category_cents": tracked, "variance_by_category_cents": variance,
            "reconciled": not any(variance.values()), "api_cents": billed,
            "api_cents_per_attempt": cents_per(billed, n + retries),
            "api_cents_per_model_accepted_invoice": cents_per(billed, pass_count),
            "review_minutes": str(D(review_seconds) / 60), "review_cents": review,
            "api_plus_review_cents_per_model_accepted_invoice": cents_per(billed + review, pass_count),
            "fallback_invoices": n - pass_count, "full_batch_with_fallback_cents": total,
            "delta_vs_manual_cents": total - manual, "passes_quality_floor": quality,
        }
    eligible = [k for k, v in results.items()
                if v["passes_quality_floor"] and v["delta_vs_manual_cents"] < 0]
    if not all(v["reconciled"] for v in results.values()):
        decision = "HOLD: token charges do not reconcile by category"
    elif not eligible:
        decision = "NO ROLLOUT: no strategy meets quality and beats the manual baseline"
    else:
        cheapest = min(results[k]["full_batch_with_fallback_cents"] for k in eligible)
        winners = [k for k in eligible if results[k]["full_batch_with_fallback_cents"] == cheapest]
        decision = ("PILOT CANDIDATE: " + winners[0] if len(winners) == 1
                    else "TIE: validate operational tradeoffs before selecting a pilot")
    return {"data": "synthetic", "minimum_acceptance_percent": floor,
            "manual_full_batch_cents": manual, "strategies": results, "decision": decision}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--scenario", type=Path, default=HERE / "scenario.json")
    config = args.parse_args()
    try:
        print(json.dumps(score(json.loads(config.scenario.read_text(encoding="utf-8-sig"))), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Invalid scenario: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

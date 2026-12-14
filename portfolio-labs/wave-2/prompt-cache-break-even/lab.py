"""Offline model of reusable prompt-prefix costs; all rates are fictional."""
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

D = Decimal
MILLION = D(1_000_000)


@dataclass(frozen=True)
class Rates:
    regular: Decimal
    write: Decimal
    read: Decimal

    def __post_init__(self):
        if not all(value.is_finite() and value >= 0
                   for value in (self.regular, self.write, self.read)):
            raise ValueError("Rates must be finite and nonnegative.")


def minimum_reads(rates):
    """Minimum reads for strictly lower modeled cost after one write."""
    penalty = Fraction(rates.write) - Fraction(rates.regular)
    saving_per_read = Fraction(rates.regular) - Fraction(rates.read)
    if penalty < 0:
        return 0
    if saving_per_read <= 0:
        return None
    return penalty // saving_per_read + 1


def compare(rates, prefix_tokens, writes, reads, bypasses):
    """Per-request prefix cost only; a request occupies one billing category."""
    if (type(prefix_tokens) is not int or prefix_tokens <= 0
            or any(type(n) is not int or n < 0 for n in (writes, reads, bypasses))
            or (reads and not writes)):
        raise ValueError("Expected a positive token count, valid counts, and a seed write for reads.")
    prefix_units = D(prefix_tokens) / MILLION
    requests = writes + reads + bypasses
    baseline = prefix_units * requests * rates.regular
    modeled = prefix_units * (
        writes * rates.write + reads * rates.read + bypasses * rates.regular
    )
    return baseline, modeled, baseline - modeled


def render():
    rates = Rates(D("2.00"), D("3.50"), D("0.50"))
    tokens = 100_000
    threshold = minimum_reads(rates)
    rows = ["Prompt cache break-even | synthetic USD | prefix only",
            f"{tokens:,} tokens/request; rates per million: regular ${rates.regular}, "
            f"write ${rates.write}, read ${rates.read}.",
            f"Minimum for savings: {threshold} reads after one write ({threshold+1} requests).",
            "",
            "Scenario | writes | reads | bypasses | regular | caching | net savings | decision"]
    for label, writes, reads, bypasses in [
        ("No reuse", 1, 0, 2),
        ("Exactly break-even", 1, 1, 2),
        ("First profitable window", 1, 2, 2),
        ("More reuse", 1, 4, 2),
        ("Expired twice: three windows", 3, 2, 2),
    ]:
        base, cost, delta = compare(rates, tokens, writes, reads, bypasses)
        decision = "CACHE" if delta > 0 else "NO CACHE"
        rows.append(f"{label} | {writes} | {reads} | {bypasses} | "
                    f"${base:.2f} | ${cost:.2f} | {delta:+.2f} USD | {decision}")
    return "\n".join(rows)


if __name__ == "__main__":
    print(render())

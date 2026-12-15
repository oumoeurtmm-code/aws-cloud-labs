"""Offline portfolio demo: publish only complete, independently reconciled exports."""
import argparse
import json
from collections import Counter
from pathlib import Path


def evaluate(control, partitions):
    """Validate a single synthetic USD billing snapshot; inputs use integer cents."""
    provider, run = control["provider"], control["run"]
    expected_list = control["partitions"]
    expected = set(expected_list)
    invoice = control["invoice_cents"]
    if not expected or len(expected) != len(expected_list) or type(invoice) is not int:
        raise ValueError("malformed synthetic control")
    seen = set()
    errors = []
    total = 0
    for partition in partitions:
        key = partition["partition"]
        if partition["provider"] != provider or partition["run"] != run:
            errors.append(f"wrong provider or run: {key}")
            continue
        if key not in expected:
            errors.append(f"unexpected partition: {key}")
            continue
        if key in seen:
            errors.append(f"duplicate partition: {key}")
            continue
        amounts = partition["amounts_cents"]
        if not isinstance(amounts, list) or any(type(cents) is not int for cents in amounts):
            errors.append(f"invalid amounts: {key}")
            continue
        seen.add(key)
        total += sum(amounts)
    missing = sorted(expected - seen)
    difference = total - invoice
    if errors:
        status = "REJECTED"
    elif missing or difference:
        status = "HOLD"
    else:
        status = "READY"
    return {"provider": provider, "status": status, "observed_cents": total,
            "invoice_cents": invoice, "difference_cents": difference,
            "missing": missing, "errors": errors}


def combined(results, *, expected_providers=("AWS", "Azure")):
    """Publish only when the independently expected providers appear exactly once."""
    expected = Counter(expected_providers)
    if not expected or any(count != 1 for count in expected.values()):
        return {"status": "HOLD", "published_cents": None}
    results = list(results)
    if (Counter(result["provider"] for result in results) != expected
            or any(result["status"] != "READY" for result in results)):
        return {"status": "HOLD", "published_cents": None}
    return {"status": "READY", "published_cents": sum(r["observed_cents"] for r in results)}


def demo(folder):
    read = lambda name: json.loads((folder / (name + ".json")).read_text(encoding="utf-8"))
    aws_control, azure_control = read("controls")
    aws = evaluate(aws_control, read("aws"))
    a, b, short, old = read("azure")
    for label, parts in [("initial_missing", [a]), ("matching_late_partition", [a, b]),
                         ("duplicate", [a, b, b]), ("invoice_variance", [a, short]),
                         ("wrong_run", [a, old]),
                         ("equal_total_but_missing", [{**a, "amounts_cents": [12000]}])]:
        azure = evaluate(azure_control, parts)
        yield {"scenario": label, "providers": [aws, azure], "combined": combined([aws, azure])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=Path(__file__).with_name("fixtures"))
    print(json.dumps(list(demo(parser.parse_args().fixtures)), indent=2))

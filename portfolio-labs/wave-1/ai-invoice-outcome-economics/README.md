# The Cheapest Model Cost More: AI Invoice Economics

**Decision: don't roll out either strategy.** The cheaper API bill ($8 vs. $10) costs more per accepted invoice (20¢ vs. 12.5¢). Neither strategy clears the 90% model acceptance floor, even though both cost less than manual processing in this simulation.

## Run it

From this folder with Python 3.10 or newer:

```text
python lab.py
python -m unittest -v
```

No packages, credentials, model calls, or cloud spend. [Scenario inputs](scenario.json) · [Full example scorecard](sample-output.json)

## Two-minute walkthrough

| Same 100 synthetic invoices | A | B | Manual baseline |
|---|---:|---:|---:|
| API bill | $8.00 | $10.00 | — |
| Model attempts, including retries | 120 | 100 | — |
| Accepted before manual fallback | 40% | 80% | — |
| API cost per accepted invoice | $0.20 | $0.125 | — |
| API + review per accepted invoice | $0.825 | $0.4375 | — |
| Complete batch, including manual fallback | $123.00 | $65.00 | $150.00 |

1. **Tie the bill first.** Reconstruct four token charge categories from the attempt counts and rates, then compare them with a separately entered mock invoice. Offsetting errors that net to zero still put the recommendation on hold.
2. **Score outcomes, not requests.** Each synthetic result must match all three answer-key fields. Retries cost money even when they don't fix the invoice. Review time applies to the entire batch, not only accepted items.
3. **Compare the same amount of completed work.** The cost of rejected invoices includes manual fallback. The decision still requires the independently chosen model acceptance floor and a lower total cost than manual processing.

Try changing the floor to 80 in a **copy** of the scenario and run `python lab.py --scenario scenario-copy.json`. B becomes a pilot candidate under those changed assumptions, not a production recommendation. Restore the original floor before presenting the default demo. The JSON rounds display-only unit ratios to hundredths of a cent; decisions use full counts and batch cents.

## Assumptions and limits

The answer key, first-pass results, retries, bill, rate card, and labor assumptions are invented. The scenario controls how many outputs match the key; it does not benchmark a real model. Token categories are mutually exclusive; charges round to cents per category. Labor assumes $30/hour, 30 seconds of review per AI-reviewed invoice, and three minutes for each manual invoice, including fallbacks. Successful manual completion is assumed. No measured latency, production savings, integration, or FOCUS conformance is claimed.

This extends the [invoice reconciliation exercise](../ai-provider-invoice-reconciliation/) from “does the bill tie?” to “does the workflow clear the business and quality gates?” See [FinOps Unit Economics](https://www.finops.org/framework/capabilities/unit-economics/), [FOCUS 1.5 release scope](https://focus.finops.org/focus-1-5-release-scope/), and the [Tokenomics Foundation's cost-to-outcome guide](https://www.tokeneconomics.com/insights/how-to-explain-ai-finops-and-ai-economics/).

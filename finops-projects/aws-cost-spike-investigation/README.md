# AWS Cost Spike Investigation

**A fictional AWS account went from $1,000 to $1,300 (+30%). Compute drove $200 of the increase even though its effective rate fell.** This lab reconciles two closed months before attributing changes and turning them into owner follow-ups.

## Run it

Requires Python 3.9+ only. No AWS login, credentials, dependencies, or paid resources. Open a terminal in this folder after extracting the ZIP.

| | Demo | Tests |
|---|---|---|
| Windows | `python investigate.py` | `python -m unittest -v` |
| macOS/Linux | `python3 investigate.py` | `python3 -m unittest -v` |

Start with the [one-page assessment](ASSESSMENT.md), or see the [actual CLI output](sample-output.md). Use `--detail` and `--controls` to supply files in the same format.

## Try it before reading the assessment

1. Sum each month in [the line items](data/detail.csv) and tie it to [the control totals](data/control_totals.csv).
2. Calculate the effect of the extra compute hours at September's rate. Then apply the rate change to October's hours. Does that explain the full compute delta?
3. Decide whom to ask about the extra hours and what evidence you'd request. Then remove October's unowned storage row from a **copy** of the input and rerun; a failed tie-out must stop the report.

## What this lab does and doesn't prove

The inputs are original fictional USD fixtures for one account, not AWS pricing, customer data, AWS CUR/FOCUS exports, or full invoices. The base case covers comparable usage-only subtotals. The signed-credit test covers a separate scenario with both detail and its control updated. The demo does not measure seasonality, confirm a root cause, or claim savings. The volume/rate split is performed only where the same line ID, service and unit match and both meters tie. Ownership gaps are already in the service totals. Amounts use decimal arithmetic.

This AI-assisted portfolio lab was validated offline. References informed the workflow, not the fixture numbers or implementation:

- [FinOps Foundation: Anomaly Management](https://www.finops.org/framework/capabilities/anomaly-management/)
- [AWS: Differences between billing data and Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/differences-billing-data-cost-explorer-data.html)
- Related portfolio piece: [AWS cost allocation tagging standard](https://github.com/oumoeurtmm-code/finops-cloud-governance/blob/main/tagging-policy/tagging-standard.md).

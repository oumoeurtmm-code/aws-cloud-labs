# AI Provider Invoice Reconciliation

Can billing and request telemetry tie without hiding an unknown? This offline lab compares an invented provider invoice against an independently supplied request-attempt cost export. It does not evaluate model quality or cost per business outcome.

## Run

Open PowerShell in this folder. Use Python 3.10+; no packages, accounts, or API calls are needed.

```powershell
python lab.py
python -m unittest -v
```

[Invoice](data/invoice.csv) · [Request telemetry](data/requests.csv) · [Example report](sample-output.txt)

## Read the result

Amounts are integer USD cents. Reconcile by provider, period, and SKU. The sample invoice is **$11.20**: **$10.10** from tracked requests, **+$2.00** shared, **−$1.00** credit, and **$0.10** unexplained on the input SKU. The tracked amount already includes **$2.10** in retry attempts and **$1.10** with no recorded team; neither belongs in the unexplained bucket. Do not force the variance, shared charge, or credit into team totals. A zero *net* gap is insufficient if individual SKUs still differ.

## Try it

Before reading the output, identify the line that doesn't tie and propose one check you would ask billing or engineering to run. Then make a **copy** of the invoice CSV, change output usage from 610 to 600, and run:

```powershell
python lab.py --invoice .\invoice-copy.csv
```

The net gap should be zero, but two SKU gaps remain; the disposition should still be **UNRECONCILED**. Exit code 2 means invalid input; an unreconciled, valid report is printed normally.

## Boundaries

All inputs and prices are invented. The model uses one provider, one period, one currency, one line per SKU, and at most one charge per request/attempt/SKU. Treat actual invoices as the billed control, verify the applicable rate and rounding rules, and review late telemetry or credit scope rather than guessing. This is a portfolio exercise, not a provider integration or accounting audit.

Next: [AI Invoice Outcome Economics](../ai-invoice-outcome-economics/) adds quality checks, review and fallback labor, and a manual baseline using a separate fictional batch.

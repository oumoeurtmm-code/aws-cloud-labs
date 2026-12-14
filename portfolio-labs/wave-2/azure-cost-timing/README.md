# Azure reservation cost timing

January shows **$1,450 actual** and **$350 amortized**. The **$1,100** difference is when the reservation cost appears, not evidence of savings. Across the 12-month term, both views total **$4,200**.

## Run on Windows

Open PowerShell in this folder:

```powershell
python lab.py
python -m unittest -v
```

Compare the result with [sample-output.txt](sample-output.txt). No Azure account, packages or live billing data required.

## Read the evidence

- [Synthetic CSV](data/costs.csv): same billing scope, USD and months in both views. One $1,200 upfront purchase and $250 non-reservation usage every month.
- [Comparison](lab.py): actual = usage + purchase; amortized = usage + reservation allocation. Reject mixed scopes, missing/duplicate months, or a reservation term that does not tie. All arithmetic uses integer cents.
- January actual includes the full $1,200 purchase. In the amortized view, each of the 12 months includes $100 instead. January’s $1,100 difference reverses as 11 differences of −$100 each.

**Practice:** Finance asks whether to book $1,100 in savings and reduce next month’s cloud budget. Which view would you start with for a charge-timing review, which would you use for internal cost allocation, and what additional data would you need to substantiate savings?

**Answer check:** Start with actual costs for purchase timing, reconciling them against the applicable billing records. Use amortized costs for the internal period view. The lab has no matched pay-as-you-go baseline or reservation utilization records, so it does not establish savings or indicate whether the commitment was well used.

This is an **AI-assisted synthetic lab**, not an Azure export or an invoice. Azure allocates reservations over time and to the resources consuming the benefit, with unused amounts separately identifiable. Here the equal monthly allocation simplifies hourly/daily proration; no credits, taxes, exchanges, refunds, or unused reservation records are modeled. For invoice reconciliation, verify matching scope, period, currency, and charge types. See [Microsoft Learn: Azure Reservations FAQ](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations-savings-plan-faq) and [Charge back Azure Reservation costs](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/charge-back-usage).

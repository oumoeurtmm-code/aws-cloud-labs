# AWS Savings Plans break-even lab

Two workloads consume **four identical units** across four hours. The steady workload consumes one per hour; the bursty workload consumes two in alternating hours. Under fictional rates of $1.00 per unit On-Demand and $0.50 per covered unit, both cost $4.00 On-Demand.

Run offline in this folder:

```powershell
python lab.py
python lab.py --commitment 0.50
python -m unittest -v
```

At a **$0.50/hour** commitment, steady costs **$2.00**, while bursty costs **$4.00**: idle hours consume $1.00 of unused commitment and active hours incur $2.00 of On-Demand overage. At $1.25/hour both exceed On-Demand. The difference is when usage lands, not how much usage there is.

Every hour, covered spend is the lesser of commitment and eligible usage valued at the plan rate. Cost is the full commitment plus uncovered usage valued at the On-Demand rate. Unused commitment never carries to the next hour. For these exact profiles and rates, steady saves for commitments strictly between $0 and $1/hour; bursty at best breaks even through $1/hour, then loses money.

**Practice:** Explain why equal monthly totals would conceal the difference. What would you want to see in a full-term downside scenario before committing?

This only models one eligible meter, constant fictional rates and four hours. It is not a purchase recommendation or an AWS price quote. A real review needs hourly eligible history, existing coverage, portfolio sharing and term risk. See [AWS Savings Plans documentation](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html).

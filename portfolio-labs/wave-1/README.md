# Portfolio labs | Wave 1

Three independent labs using fictional records. No AWS, Azure or model-provider account needed. Use Python 3 with its standard library.

## Run on Windows

Open PowerShell in this `portfolio-labs/wave-1` folder in your GitHub checkout, then run:

```powershell
Set-Location '.\shared-cloud-cost-allocation'
python lab.py
python -m unittest -v

Set-Location '..\employee-offboarding-evidence'
python lab.py
python -m unittest -v

Set-Location '..\ai-provider-invoice-reconciliation'
python lab.py
python -m unittest -v
```

Use `python`, not `py -3`. All 18 tests passed in the cloud. Windows instructions are provided; Wave 1 has not been run on Windows yet.

## Practice order

1. [Shared cloud cost allocation](shared-cloud-cost-allocation/README.md): close the bill to the cent and show what still needs an owner. This is your strongest next FinOps interview example.
2. [Employee offboarding evidence](employee-offboarding-evidence/README.md): identify the control exception and say what evidence would close it.
3. [AI provider invoice reconciliation](ai-provider-invoice-reconciliation/README.md): distinguish billable attempts from outcomes and show any unexplained difference instead of hiding it.

For each, write a short decision note: **what ties out, what doesn't, who owns the next step**. The scripted checks are not a substitute for an analyst's explanation. Keep the case data synthetic; don't add work logs, account IDs, or customer data.

## Backlog

The other ideas are follow-ons, not prerequisites. CloudTrail privileged-change triage is a separate exercise.

- **Cloud FinOps:** Azure actual versus amortized, forecast versus actual, Savings Plans break-even, rightsizing with performance checks, billing data quality.
- **IAM / GRC:** Entra baseline gap review, SaaS vendor risk, backup-and-restore evidence, NIST CSF current-to-target.
- **AI FinOps:** cache break-even, provisioned versus on-demand capacity, agent spend guardrails, retrieval cost versus answer quality, and AI feature showback.

Finish one write-up you can explain before starting the next wave. Don't add a dashboard, deploy paid infrastructure, or publish to a repository just to increase the project count.

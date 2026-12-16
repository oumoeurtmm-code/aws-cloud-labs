# Multi-cloud billing data quality gate

**Decision:** Release AWS's independently reconciled $92 provider result, but hold the combined AWS/Azure report until Azure's matching-run partition B arrives and its data ties to the $120 invoice. With both gates clear, release $212. Never count a partial total as reduced spend.

## Run locally

From this folder, with Python 3 and no third-party packages:

```
python lab.py
python -m unittest -v
```

No credentials, cloud deployments, or data downloads. [Example JSON output](demo-report.json) uses integer cents. [Fixtures](fixtures/) are synthetic; the two invoices are independent controls, not totals recomputed from the delivered partitions.

| Scenario | Azure observed / invoice | Analyst action |
| --- | ---: | --- |
| Partition B missing | $70 / $120 | Hold combined; request the missing file for the same run. |
| Matching B arrives | $120 / $120 | Both providers reconcile; release $212. |
| Duplicate B | $120 / $120 after ignoring repeat | Reject snapshot; resolve duplicate and rerun; do not double count. |
| B is present but $1 short | $119 / $120 | Hold; trace the billed-cost variance. |
| B belongs to an earlier run | $70 / $120 after rejecting B | Reject snapshot; do not splice runs. |
| A happens to equal invoice, B still missing | $120 / $120 | Hold; arithmetic does not prove completeness. |

The combined gate also requires one result from each independently expected provider, AWS and Azure. A missing, duplicate, or unexpected provider prevents publication even if every supplied result is marked ready.

The modeled gate checks provider/run, expected partition identity, duplicate files, and invoice tie-out. It assumes one closed billing scope, USD, a comparable billed-cost basis, and independent invoice totals already aligned to that scope. It does not validate file checksums, invoice lineage, data freshness, line-item uniqueness, or schema versions. In production, verify those independently and align provider-specific periods, accounts, taxes, credits, currency, and export-run identity before comparing totals. This is not an AWS or Azure schema, actual bill, or production approval.

## Provider references

- [AWS Data Exports: manifest files](https://docs.aws.amazon.com/cur/latest/userguide/dataexports-manifest.html)
- [Microsoft: Create and manage Azure Cost Management exports](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-improved-exports)

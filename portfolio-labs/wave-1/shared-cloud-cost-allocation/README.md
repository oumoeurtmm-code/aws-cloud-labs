# Shared Cloud Cost Allocation

Allocate a fictional shared platform bill across three teams and an explicit Unallocated bucket. Showback reports which teams drove costs; it doesn't charge their budgets.

**Result:** The $517.51 source bill ties to $517.51 in showback. $37.50 remains Unallocated ($32.50 direct plus $5.00 of shared usage), not savings. This is synthetic practice, not a provider invoice or client result.

## Run locally

Python 3.9+; no cloud connection, credentials, packages or deployments. From this folder in PowerShell:

```powershell
python lab.py
python -m unittest -v
```

## Follow the layers

1. [Evidence](billing.csv): one synthetic invoice, one shared charge, direct charges and usage units. Blank ownership stays visible as Unallocated. Usage rows are nonbillable evidence for relative splits.
2. [Allocation SQL](allocation.sql): prorate the shared cost by usage, floor each result to a cent, then give leftover cents to the largest fractional remainders. Ties use alphabetical team order. Direct charges retain their signs.
3. [Showback](sample-output.md): report spend by owner and tie the resulting cents back to the in-scope input. Tests cover amount matching, rounding and bad evidence. This is an internal tie-out to a single input, not independent invoice verification.
4. [Control decisions](#practice): don't redistribute unowned usage to known teams and don't ship a showback if the usage basis is missing.

## Practice

The shared bill is $100.01 and Platform used 50 of 100 units. Before running the demo, calculate Platform's shared share and explain why it gets the leftover cent. Then assign the five unowned usage units to Support in a **copy** of the CSV. Run `python lab.py --input path-to-copy.csv`. What changed, and why does the unowned direct charge remain?

This AI-assisted lab uses an intentionally narrow policy: one USD bill and one usage-weighted pool. Production adoption needs agreement on drivers, treatment of shared credits, and a source invoice control. Reference: [FinOps Foundation: Allocation](https://www.finops.org/framework/capabilities/allocation/).

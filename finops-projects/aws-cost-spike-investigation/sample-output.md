# AWS cost spike investigation

Synthetic demo. In-scope USD subtotals, not full invoices.

Both months reconcile to controls ($0.00 residual each).
Net: $1,000.00 to $1,300.00; change +300.00 USD (+30.0%).

| Service | 2026-09 USD | 2026-10 USD | Change USD |
|---|---:|---:|---:|
| Compute | 500.00 | 700.00 | +200.00 |
| Database | 300.00 | 360.00 | +60.00 |
| Storage | 200.00 | 240.00 | +40.00 |

## Matched meter breakdown
- Compute (ec2-demo): 1,000 to 1,750 instance_hour; $0.50 to $0.40 per unit. Volume +375.00 USD; rate -175.00 USD; net +200.00 USD.

Net spend on lines missing an owner: $40.00 to $80.00. Already included in service totals; not savings.
Use the breakdown to ask the owner what changed. Billing data does not establish root cause.

# AWS cost assessment | One account, two closed months

**Decision:** Investigate compute usage with Team A first. Don't recommend rightsizing or a commitment purchase until the team confirms what generated the additional hours and whether they will persist.

### What changed

September's **$1,000** and October's **$1,300** both match the simulated controls exactly. Compute accounts for **$200** of the $300 increase, database **$60**, and storage **$40**.

Compute went from 1,000 to 1,750 instance-hours as the modeled rate went from $0.50 to $0.40 per hour. Holding the earlier rate constant, volume added **$375**. Applying the lower rate to the current volume offset **$175**, leaving **+$200**. That explains the billing math, not why more hours were used.

### Who does what next

| Priority | Route to | Request |
|---|---|---|
| 1 | Team A | Match the extra 750 instance-hours to a deployment, traffic change, or schedule change. Identify affected workloads and whether the increase should repeat. |
| 2 | Cloud billing owner | Assign an owner to $80 of October storage. That's $40 more than September and already included in storage; it is not savings. |
| 3 | Shared database service owner | Confirm which usage or configuration changed and whether the $60 increase is expected. The fixture lacks evidence for allocating it to individual teams. |

**Close the review when** the owners document the evidence behind the changes, the storage exception has a named reviewer, and the next forecast explicitly includes any confirmed recurring increase. Track unresolved items separately. No savings or abnormal behavior confirmed.

**Scope:** Synthetic closed-month USD usage subtotal for one account. No full-invoice reconciliation, customer data, or live AWS verification.

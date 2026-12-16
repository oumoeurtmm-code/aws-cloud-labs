# Answer key | two triage tickets

Both events show the IAM action `AttachRolePolicy` in recipient account `111122223333`, with issuer role `DemoChangeOperator`. The STS ARN ends in the **session name**; the IAM ARN in `sessionIssuer` identifies the role. A session name is not proof of the human behind it. Neither event records an API error. A null response is not, by itself, an API failure or proof of current attachment state.

| UTC / event ID suffix | Evidence | Analyst decision |
|---|---|---|
| 15:05 / 001 | Session `release-714` targets `DemoAuditRole` and `DemoProtectedAuditRead`. Approved CHG-714 matches account, action, session ARN, target, policy and 15:00–15:30 UTC window. | **Close expected change** in the exercise. Record the matching ticket and evidence; don't generalize the disposition to unrelated activity. |
| 15:45 / 002 | Session `shift-review` targets `DemoMetricsRole` with the same policy. CHG-715 aligns with the recorded scope and time but is **pending**. | **Escalate for validation** to the IAM owner or SOC lead. Confirm change authorization and session provenance; verify the current policy attachment and review later relevant audit events through approved investigation channels. |

**Uncertainty:** The second event is neither confirmed malicious nor known authorized. The log alone does not prove who held the credentials, what the newly attached policy permits in context, whether permissions were used, or whether the attachment remains. Don't claim compromise or take containment actions from this fixture.

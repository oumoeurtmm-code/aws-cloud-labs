# AWS SOC lab: CloudTrail IAM change triage

**Your job:** Triage two flagged IAM policy attachments. Close the expected change only when the audit record matches approved change evidence. Escalate the other without claiming a compromise you can't prove.

This is a synthetic tabletop with a local evidence replay; it creates no AWS changes, makes no network calls, and uses no keys, accounts or real customer data.

## Work it, then test it

1. Open [WORKSHEET.md](WORKSHEET.md) and inspect [CloudTrail records](fixtures/cloudtrail.json) and [change tickets](fixtures/change_tickets.csv) before looking at the script or answers.
2. From PowerShell opened in this folder, run:

   ```powershell
   python triage.py
   python -m unittest -v
   ```

   On macOS/Linux use `python3`. Python 3.9+ and its standard library are enough.
3. Compare your work with [ANSWERS.md](ANSWERS.md) and the [expected replay](sample-output.txt). Expect one close, one escalation, and six passing tests.
4. Try a negative test: copy the ticket CSV, set the approved ticket's window end to `2026-12-08T15:05:00Z`, then run `python triage.py --tickets .\my-tickets.csv`. Both cases should escalate. The window includes its start and excludes its end.

The replay matches account, action, exact session ARN, role, policy ARN and window. Only an **approved** ticket with a unique match closes the exercise case. It is an intentionally narrow rule, not a production detection or proof that a policy remains attached now. In real investigations, verify record scope, configuration and identities with the appropriate teams before recommending containment.

## AWS references

- [CloudTrail record contents](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html)
- [CloudTrail userIdentity fields](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-user-identity.html)
- [CloudTrail management events](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-management-events-with-cloudtrail.html)

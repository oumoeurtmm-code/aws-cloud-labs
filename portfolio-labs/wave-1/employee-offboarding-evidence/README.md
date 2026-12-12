# Employee Offboarding Evidence

**Scenario:** An HR notice triggers offboarding at 15:00 UTC. The fictional policy allows 60 minutes to collect successful identity revocation evidence across Entra, VPN and SaaS. At 17:00 UTC, two systems have qualifying success evidence; one requires follow-up. This is a portfolio exercise, not a company audit, service ticket or integration.

| Layer | File |
|---|---|
| Evidence | [HR notice and system event records](evidence.json) |
| Assessment | [Read-only UTC and policy checks](lab.py) |
| Validation | [Six automated checks](test_lab.py), [expected report](sample-output.txt) |
| Analyst decision | [Practice worksheet and answer](WORKSHEET.md) |

## Run locally

Python 3.9+; standard library, no credentials, no packages or account changes.

```powershell
python lab.py
python -m unittest -v
```

Practice the worksheet before opening the sample report. The automated review compares exact fictional identity, system and action, then checks the latest qualifying event observed as of review. Evidence at the deadline counts on time; a successful event found late still violates the fictional SLA. Missing evidence is not the same as a confirmed live-access finding. A directory account disable is not by itself proof that all VPN/SaaS access and active sessions were invalidated. Production controls also need authoritative identity correlation, tenant-specific identity/session checks, coverage validation, log provenance and analyst approval.

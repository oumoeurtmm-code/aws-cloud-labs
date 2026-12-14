# Entra baseline evidence review (offline)

**Question:** Can the reviewer support each result with evidence from the declared scope, or only show that a setting exists? This is a read-only portfolio exercise with fictional, simplified inputs. It does not run ScubaGear, assess a real tenant, prescribe configuration changes, or claim compliance.

## Run it on Windows

From this folder in PowerShell, using Python 3.9+ with its standard library:

```powershell
python lab.py
python -m unittest -v
```

The report should match [sample-output.txt](sample-output.txt). To try variations, copy `evidence.json` to `practice.json` and run `python lab.py --evidence practice.json` after making changes in the copy. No tenant, network connection, or credentials are needed.

## Review the evidence

| Lab check | Evidence | Result |
|---|---|---|
| Legacy authentication block | CA-101 is report-only | **FAIL** against the lab requirement for enforcement. This does not establish whether an actual legacy sign-in succeeded. |
| Privileged phishing-resistant MFA | CA-102 and complete fictional roster ROLE-201 | **PASS** for the declared, active interactive admin population. It says nothing about users or resources outside the sample. |
| Emergency access evidence | EMER-301 lists the inventory but has no review/test result | **UNKNOWN**. An inventory is not proof of operability or a completed access review. |

`NOT_APPLICABLE` means a check is explicitly outside the scenario's scope, not that it passed. A missing scope declaration is `UNKNOWN`. The input format is a normalized analyst handoff, **not** an Entra export schema. In real reviews, establish licensing, scope, effective assignments, exclusions, alternate protections, evidence completeness and dates before reporting. The lab trusts its supplied synthetic evidence; it does not independently verify those fields or change access. The review-date header is not a freshness check.

**Try it:** Set `all_in_scope_resources` to `true` if necessary and CA-101 to `enforced`. Separately remove one admin from CA-102 coverage and re-run. Write a short note naming the evidence, disposition, follow-up owner and missing proof for each item. Explain why turning a policy on is different from proving coverage.

### References

- [CISA SCuBA Microsoft Entra ID baseline](https://github.com/cisagov/ScubaGear/blob/main/PowerShell/ScubaGear/baselines/aad.md). The first two checks are illustrative adaptations; the emergency-access row is an evidence exercise, not an implementation of a named CISA control.
- [Microsoft Learn: Conditional Access report-only mode](https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-conditional-access-report-only).
- [Microsoft Learn: Manage emergency access accounts in Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/security-emergency-access).

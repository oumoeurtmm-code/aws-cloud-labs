# SOC Lab 01: Sentinel-style sign-in and MFA triage

Two fictional sign-in alerts. Which do you close, and which do you escalate?

You are the first analyst on shift. Correlate the sign-in time, identity, device,
approved VPN session, and independent user confirmation. An IP match or a
successful MFA result on its own does not tell you who intended the sign-in.

## Try it on Windows

Requires Python 3.9+ (standard library only). No cloud login, subscriptions, or live telemetry.

1. Open PowerShell in this lab folder. Open [the worksheet](WORKSHEET.md) and inspect
   [the synthetic evidence](data/cases.json) before running the replay.
2. Write down a decision for each case and cite the event IDs.
3. Run these commands:

   ```powershell
   python triage.py
   python -m unittest -v
   ```

4. Look for one CLOSE and one ESCALATE, and compare your own reasoning with
   [the answer key](ANSWERS.md). The tests check the evidence dependencies,
   not whether an actual user or session is safe.
5. Try `python triage.py --case ENTRA-02` to see only the second ticket.
   For a stretch exercise, make a copy of the JSON, change `authorized_channel`
   to `false` for ENTRA-01, and pass the copy with `--data`. Could you still close?

The Python output is exercised offline. [triage.kql](triage.kql) is an optional,
standalone query using inline synthetic data; it has not been executed against
Sentinel. The synthetic fields are simplified, not an export schema. In a real
workspace use [SigninLogs](https://learn.microsoft.com/azure/azure-monitor/reference/tables/signinlogs):
`UserPrincipalName`, `IPAddress`, `AppDisplayName` and `CreatedDateTime` are
useful pivots; inspect `DeviceDetail`, `ResultType`, and
`AuthenticationDetails` rather than transplanting the exercise's labels.
Approved VPN sessions and user confirmations are separate evidence sources.
See [Microsoft's incident investigation workflow](https://learn.microsoft.com/azure/sentinel/investigate-incidents)
and [Microsoft's KQL datatable reference](https://learn.microsoft.com/kusto/query/datatable-operator).

**Portfolio scope:** AI-assisted lab built with fictional data and tested
offline; not proof of production Sentinel operation or an actual incident.

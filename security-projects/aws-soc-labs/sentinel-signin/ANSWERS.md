# Worked tickets

## ENTRA-01 | Close this alert as expected activity

**Target:** Alex, Mail, 15:02 UTC. F01 is an earlier failure; S01 succeeds.
VPN-71 independently matches Alex, managed LAP-14, the egress IP and the
active time window. CONF-81 corroborates S01 through a verified channel.

**Handoff:** Record the evidence IDs and close this alert. Neither the
initial failure nor the decision establishes what happened in unrelated sessions.

## ENTRA-02 | Escalate; account compromise not established

**Target:** Sam, Files, 18:01 UTC. F02 is an earlier failure; S02 succeeds.
VPN-72 is for a different egress IP and provides no matching device evidence
for S02. CONF-82 says Sam did not recognize the event through a verified
channel. The target's device management status is unknown and an MFA result
alone does not confirm user intent.

**Handoff:** Preserve the sign-in and confirmation records, and route them to
identity response. Request related sign-ins and app audit records, including
whether access occurred after the sign-in. Suggest reviewing whether session
revocation is appropriate with the authorized responder. Do not claim the
account was compromised or any file was accessed.

**Stretch:** Don't close on IP alone. Confirm the specific session's time,
device and user attribution, or obtain a documented independent explanation.

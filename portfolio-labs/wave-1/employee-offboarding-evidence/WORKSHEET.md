# Analyst worksheet

1. Record the HR notice ID, effective time and deadline. Which evidence IDs support your decision for each system?
2. Draft a one-sentence handoff for the exception. Identify the owner, what's known, and what evidence would close it.
3. On a copy of evidence.json, add a successful event for the same SaaS account one minute after the deadline. Does the disposition change? What if the event belongs to a different employee?

## Check your answer

HR-014 started the case; access removal was effective at 15:00 UTC and evidence was due by 16:00 UTC. ENT-221 and VPN-310 supply timely success evidence. SAAS-401 is a failed attempt, not successful completion evidence. The SaaS access owner should confirm the effective access state, verify that any required revocation is completed via the approved workflow, and attach dated evidence. Do not claim the user still has access without corroboration. A valid late event resolves the evidence gap but records a late control result; an unrelated identity does not change this case.

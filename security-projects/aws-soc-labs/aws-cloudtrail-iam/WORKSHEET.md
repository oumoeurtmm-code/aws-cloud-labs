# Analyst worksheet | AWS IAM change review

Start a 15-minute timer. The two records are deliberately out of order. Use UTC and write a five-line ticket per case before running the replay.

1. **Alert and evidence:** Sequence the two records. Record event ID, account, action, role and policy.
2. **Actor context:** Write down the session ARN and issuer. Which identifies the role and which identifies a session? What would verify who used it?
3. **Outcome:** Was an API error logged? Does `responseElements: null` by itself prove failure? What current-state evidence is missing?
4. **Change control:** Match exact scope, ticket status, and time window. Is a pending ticket approval? Would you close or escalate?
5. **Next step:** Write what you know, what you don't, and who should confirm it. For the escalation, propose a follow-up without calling the event a proven compromise.

Interview drill: Explain in 60 seconds why a successful-looking API call and an approved change are two different questions.

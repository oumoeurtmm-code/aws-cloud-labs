# AI prompt cache break-even

A fictional recurring 100,000-token prefix costs $2.00 per million tokens at the normal input rate, $3.50 to write, and $0.50 to read. Rates are illustrative, not AWS or model-provider prices. This is an offline planning exercise, not a recommendation to enable caching in production.

## Run

Open PowerShell in this folder:

```powershell
python lab.py
python -m unittest -v
```

See [sample output](sample-output.txt). No SDK, key, cloud account, or network call is needed.

## Explain the decision

Compare the *same requests and prefix tokens* in both columns. Each request is classified as a write (cache population or repopulation), a read (hit), or a bypass (ordinary input charge; no write). A miss that repopulates is a **write**, not a second line billed again as regular input. Identical suffix/output costs are outside the comparison, so these figures are not total inference cost.

A first write costs $0.15 extra; each read saves $0.15. **One read ties; two reads save $0.15.** Two bypass requests raise both totals equally. If the prefix is populated three times and read only twice, the same rates yield a $0.15 loss; do not cache under that modeled pattern.

A window is a period in which the same eligible prefix remains reusable. TTL (time to live), request spacing, prefix changes, and provider behavior affect how many reads fall inside the window. The lab takes observed or assumed counts, not timestamps; it does not simulate expiry, cache-hit probability, price tiers, or response quality. On a real workload, validate reported write/read counts, rates and useful outcomes before rollout. See [AWS Bedrock prompt caching documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html) for model-specific eligibility and TTL behavior.

### Practice

At the same rates, calculate the two costs for nine requests: two writes, two reads and five bypasses. Then keep nine requests but turn one of the bypasses into a read. Which case is worth caching on prefix cost alone?

**Check:** Both policies cost $1.80 in the first case. With one bypass changed to a read, regular input stays at $1.80 and the caching policy drops to $1.65.

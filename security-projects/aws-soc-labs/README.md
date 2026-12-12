# SOC analyst starter labs

Two defensive exercises based on fictional Microsoft Entra and AWS CloudTrail records. Run either offline with Python; no cloud account or credentials needed.

| Layer | Sentinel sign-in triage | AWS CloudTrail IAM triage |
|---|---|---|
| Evidence | [Synthetic sign-ins, VPN and confirmation records](sentinel-signin/data/cases.json) | [CloudTrail fixture](aws-cloudtrail-iam/fixtures/cloudtrail.json) and [change tickets](aws-cloudtrail-iam/fixtures/change_tickets.csv) |
| Analysis | [Python replay](sentinel-signin/triage.py) and [optional KQL](sentinel-signin/triage.kql) | [Python replay](aws-cloudtrail-iam/triage.py) |
| Validation | [Tests](sentinel-signin/test_triage.py) and [expected output](sentinel-signin/sample-output.txt) | [Tests](aws-cloudtrail-iam/test_triage.py) and [expected output](aws-cloudtrail-iam/sample-output.txt) |
| Analyst decisions | [Worksheet](sentinel-signin/WORKSHEET.md) and [answer key](sentinel-signin/ANSWERS.md) | [Worksheet](aws-cloudtrail-iam/WORKSHEET.md) and [answer key](aws-cloudtrail-iam/ANSWERS.md) |

## Try it

Start with the [Sentinel lab README](sentinel-signin/README.md), then open the [CloudTrail lab README](aws-cloudtrail-iam/README.md). In either lab folder, run `python triage.py` and `python -m unittest -v`.

Each exercise has one evidence-backed closure and one escalation for more evidence. Write your disposition before checking the answers. All 12 Python tests passed on Windows and Linux against synthetic inputs. The optional KQL sample has not been run against live Sentinel. These are AI-assisted portfolio labs, not production incident records.

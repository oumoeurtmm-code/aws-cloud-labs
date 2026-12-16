# aws-cloud-labs

![AWS](https://img.shields.io/badge/AWS-Cloud_Engineering-FF9900?style=flat&logo=amazon-aws&logoColor=white)
![FinOps](https://img.shields.io/badge/FinOps-Cost_Aware-00B4D8?style=flat&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyQzYuNDggMiAyIDYuNDggMiAxMnM0LjQ4IDEwIDEwIDEwIDEwLTQuNDggMTAtMTBTMTcuNTIgMiAxMiAyem0xIDE1aC0ydi02aDJ2NnptMC04aC0yVjdoMnYyeiIvPjwvc3ZnPg==&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green?style=flat)
![Status](https://img.shields.io/badge/status-active-brightgreen?style=flat)

Hands-on AWS lab series built for **cloud engineering and FinOps practice** — infrastructure exercises cover deployment and cleanup; the featured case studies run offline on synthetic data.

> Built by an IT professional with 13+ years in enterprise infrastructure, now going deep on AWS, FinOps, and AI-assisted cloud automation.

---

## Start here: featured case studies

Four offline investigations with synthetic data. Each ends with a decision and the evidence needed to support it. No AWS login or cloud spend required.

| Case study | What the evidence supports |
| --- | --- |
| ☁️ [AWS spend investigation](finops-projects/aws-cost-spike-investigation/ASSESSMENT.md) | **+$300** across two months. Compute drove $200; $80 of October storage needs an owner. That is not a savings claim. |
| 🤖 [AI invoice outcome economics](portfolio-labs/wave-1/ai-invoice-outcome-economics/README.md) | **90% acceptance gate.** Neither option cleared it. The cheaper API bill cost more per accepted invoice. |
| 🛡️ [Defensive alert triage](security-projects/aws-soc-labs/README.md) | **2 synthetic cases.** Use Entra and CloudTrail evidence to decide whether to close or escalate. |
| 📊 [Multi-cloud billing quality](finops-projects/billing-data-quality-gate/README.md) | **$212 synthetic total.** An incomplete provider export blocks publication until the data checks pass. |

[View the visual portfolio](https://oumoeurtmm-code.github.io/#case-studies) · [IAM offboarding evidence](portfolio-labs/wave-1/employee-offboarding-evidence/README.md)

## AWS Labs

| # | Project | Stack | Status | Docs | Live |
|---|---------|-------|--------|------|------|
| 01 | Static Website on AWS | S3 · CloudFront · IAM · CloudWatch | ✅ Complete | [README](projects/01-static-website-aws-fundamentals/README.md) | [View](https://oumoeurtmm-code.github.io/projects/01-static-website-aws-fundamentals/) |
| 02 | EC2 + VPC + Security Groups | EC2 · VPC · Subnets · SGs · SSM | ✅ Complete | [README](projects/02-ec2-vpc-security-groups/README.md) | [View](https://oumoeurtmm-code.github.io/projects/02-ec2-vpc-security-groups/) |
| 03 | RDS + EC2 Two-Tier App | RDS · EC2 · VPC · Secrets Manager | ✅ Complete | [README](projects/03-rds-ec2-two-tier/README.md) | [View](https://oumoeurtmm-code.github.io/projects/03-rds-ec2-two-tier/) |
| 04 | Lambda + API Gateway | Lambda · API GW · IAM · CloudWatch | ✅ Complete | [README](projects/04-lambda-api-gateway/README.md) | [View](https://oumoeurtmm-code.github.io/projects/04-lambda-api-gateway/) |
| 05 | Multi-Tier with ALB + Auto Scaling | ALB · ASG · CloudWatch · SNS · FinOps | 🔵 In Progress | [README](projects/05-multi-tier-alb-autoscaling/README.md) | — |

---

## FinOps Projects

Cost engineering projects that run alongside the AWS labs — using real AWS APIs and Python to build visibility, alerting, and optimization workflows.

| Project | Stack | Status | Docs |
|---------|-------|--------|------|
| AWS Cost Explorer Dashboard | Cost Explorer API · Python · boto3 | 🔵 In Progress | [README](finops-projects/aws-cost-explorer-dashboard/README.md) |
| Budget Alerts & Anomaly Detection | AWS Budgets · Cost Anomaly Detection · SNS | 🔵 In Progress | [README](finops-projects/budget-alerts-anomaly-detection/README.md) |
| Cost Optimization | Savings Plans · Right-sizing · Trusted Advisor | 🔵 In Progress | [README](finops-projects/cost_optimization/README.md) |
| FinOps Best Practices | FinOps Foundation lifecycle docs | 📝 Reference | [README](finops-projects/best_practices/README.md) |

---

## Other Projects

| Project | Stack | Status | Docs | Live |
|---------|-------|--------|------|------|
| n8n + OpenCode IT Automation | n8n · OpenCode · Claude Code · Okta · Entra | ✅ Complete | [README](projects/n8n-opencode-it-automation/README.md) | [View](https://oumoeurtmm-code.github.io/projects/n8n-opencode-it-automation/) |
| Project Tracker | HTML · JS | ✅ Live | — | [View](https://oumoeurtmm-code.github.io/projects/project-tracker/) |

---

## Philosophy

The deployable infrastructure labs follow this pattern:

```
Deploy → Learn → Clean Up
```

1. **Deploy** — automated scripts create all infrastructure, no console-clicking required
2. **Learn** — step-by-step README with CLI commands, exam notes, and FinOps callouts
3. **Clean Up** — automated cleanup scripts destroy every resource to prevent runaway costs

---

## Getting Started

### Prerequisites

```bash
# AWS CLI v2
aws --version           # aws-cli/2.x.x

# Verify authentication
aws sts get-caller-identity
```

### Quick Start — Run Any Lab

```bash
# Clone the repo
git clone https://github.com/oumoeurtmm-code/aws-cloud-labs.git
cd aws-cloud-labs

# Deploy a lab (example: Lab 01)
bash projects/01-static-website-aws-fundamentals/scripts/deploy.sh

# Always clean up after your session
bash projects/01-static-website-aws-fundamentals/scripts/cleanup.sh
```

---

## Tagging Standard

All AWS resources use consistent tags for cost allocation and resource tracking:

| Tag Key | Value |
|---------|-------|
| `Project` | `aws-cert-study` |
| `Environment` | `learning` |
| `Owner` | `oumoeurtmm` |
| `CostCenter` | `personal-dev` |
| `ManagedBy` | `manual` |

Verify no resources remain after cleanup:

```bash
aws resourcegroupstaggingapi get-resources \
    --tag-filters Key=Project,Values=aws-cert-study \
    --query 'ResourceTagMappingList[].ResourceARN'
# Should return: []
```

---

## FinOps Principles Applied

- **Shift-Left Costing** — evaluate cost impact before implementing any change
- **Resource Lifecycle** — every resource created has an explicit cleanup strategy
- **Tagging First** — all resources tagged at creation for cost allocation
- **No Hardcoded Names** — resource identifiers use environment variables
- **CNCF-Preferred Tools** — open-source tooling defaults to CNCF-backed projects

---

## Repository Structure

```
aws-cloud-labs/
├── projects/
│   ├── 01-static-website-aws-fundamentals/   # S3 · CloudFront · IAM · CloudWatch
│   ├── 02-ec2-vpc-security-groups/           # EC2 · VPC · Subnets · SSM
│   ├── 03-rds-ec2-two-tier/                  # RDS · EC2 · Secrets Manager
│   ├── 04-lambda-api-gateway/                # Lambda · API GW · CloudWatch
│   ├── 05-multi-tier-alb-autoscaling/        # ALB · ASG · CloudWatch · FinOps
│   ├── n8n-opencode-it-automation/           # n8n · Claude · Okta · Entra
│   └── project-tracker/
├── finops-projects/
│   ├── aws-cost-explorer-dashboard/          # Cost Explorer API + Python viz
│   ├── budget-alerts-anomaly-detection/      # AWS Budgets + Anomaly Detection
│   ├── cost_optimization/                    # Savings Plans + Right-sizing
│   ├── best_practices/                       # FinOps Foundation lifecycle
│   └── open_source_tools/
└── security-projects/                        # defensive SOC practice
```
## AWS + Terraform Track

Terraform is the next layer of this repository — first build AWS services manually to understand what you're automating, then codify with Infrastructure as Code.

### Progression

1. **Manual AWS fundamentals** — IAM, EC2, S3, VPC, RDS, Route 53, Security Groups, Load Balancers
2. **Terraform core** — `provider`, `resource`, `variable`, `output`, `locals`, `data`, `module`
3. **Intermediate infrastructure** — production VPC, ALB + Auto Scaling, RDS
4. **Professional Terraform** — remote state, S3 backend, DynamoDB locking, reusable modules
5. **CI/CD** — GitHub Actions for `terraform fmt`, `terraform validate`, and `terraform plan` on every pull request

### Planned Terraform Labs

| Project | Terraform Creates | Purpose |
|---|---|---|
| **01 — Single EC2 Instance** | EC2 · Security Group · Elastic IP | Provider, resource, variables, outputs |
| **02 — Static Website** | S3 bucket · bucket policy · static website hosting | Object storage, policies, hosting config |
| **03 — Production VPC** | VPC · public/private subnets · IGW · NAT Gateway · route tables | Networking depth |
| **04 — Web Application Stack** | VPC · EC2 · ALB · Auto Scaling Group · Security Groups | Production-style web tier |
| **05 — Database Infrastructure** | RDS PostgreSQL · private subnet group · secrets storage | Persistent data layer with secure placement |

### Target Structure

```text
terraform/
├── labs/
│   ├── 01-ec2-eip/
│   ├── 02-s3-static-website/
│   ├── 03-production-vpc/
│   ├── 04-alb-asg-web-stack/
│   └── 05-rds-postgres/
├── modules/
│   ├── vpc/
│   ├── ec2/
│   ├── alb/
│   └── rds/
└── environments/
    ├── dev/
    ├── test/
    └── prod/
```

> Project pages are automatically synced to [oumoeurtmm-code.github.io](https://oumoeurtmm-code.github.io) via GitHub Actions on every push.

---

<div align="center">
  <sub>Built with curiosity · Powered by cloud · Secured by default</sub>
</div>

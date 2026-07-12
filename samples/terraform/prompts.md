# prompts.md — `samples/terraform/`

> **Vibe Coding Audit Log** · Folder: `samples/terraform/`  
> **Master log:** [../../prompts.md](../../prompts.md)  
> **Agent guide:** [../../AGENTS.md](../../AGENTS.md)

## Scope

Sample Terraform files demonstrating common security violations.

## Prompts affecting this folder

### Turn 5 — Start Build
**Agent action:** Created intentionally insecure and secure Terraform examples.

## Files

| File | Issues flagged |
|------|----------------|
| `insecure_main.tf` | Public S3, open SSH/DB ports, hardcoded password, IAM `*`, public RDS, unencrypted EBS |
| `secure_logging.tf` | Proper S3 encryption, public access block, CloudTrail |

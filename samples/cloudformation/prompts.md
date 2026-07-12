# prompts.md — `samples/cloudformation/`

> **Vibe Coding Audit Log** · Folder: `samples/cloudformation/`  
> **Master log:** [../../prompts.md](../../prompts.md)  
> **Agent guide:** [../../AGENTS.md](../../AGENTS.md)

## Scope

Sample CloudFormation JSON template with intentional security misconfigurations.

## Prompts affecting this folder

### Turn 5 — Start Build
**Agent action:** Created `insecure-stack.json` with public S3, open SSH, and publicly accessible RDS.

## Files

| File | Issues flagged |
|------|----------------|
| `insecure-stack.json` | PublicReadWrite S3, 0.0.0.0/0 SSH, hardcoded DB password, PubliclyAccessible RDS |

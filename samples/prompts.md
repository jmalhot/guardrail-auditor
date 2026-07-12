# prompts.md — `samples/`

> **Vibe Coding Audit Log** · Folder: `samples/`  
> **Master log:** [../prompts.md](../prompts.md)  
> **Agent guide:** [../AGENTS.md](../AGENTS.md)

## Scope

Sample Infrastructure-as-Code files with intentional security misconfigurations for demo scanning.

## Prompts affecting this folder

### Turn 5 — Start Build
**Agent action:** Created sample IaC fixtures so reviewers can run scans without cloud accounts.

## Subfolders

| Folder | Audit log |
|--------|-----------|
| `terraform/` | [terraform/prompts.md](terraform/prompts.md) |
| `cloudformation/` | [cloudformation/prompts.md](cloudformation/prompts.md) |

## Usage

Click **Run Sample Scan** on the dashboard, or:

```bash
curl -X POST http://localhost:8000/api/v1/scans \
  -H "Content-Type: application/json" \
  -d '{"name": "Demo", "source_path": "./samples"}'
```

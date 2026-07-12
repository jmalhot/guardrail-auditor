# prompts.md — `app/services/`

> **Vibe Coding Audit Log** · Folder: `app/services/`  
> **Master log:** [../../prompts.md](../../prompts.md)  
> **Agent guide:** [../../AGENTS.md](../../AGENTS.md)

## Scope

Business logic: IaC scanner, security rules, risk scoring, scan orchestration, webhook alerts.

## Prompts affecting this folder

### Turn 5 — Start Build
**Agent action:** Built the security guardrail engine:
- `rules.py` — 10-rule CIS-style baseline (SEC-001 through SEC-010)
- `scanner.py` — Terraform/CloudFormation file parser
- `risk_scorer.py` — weighted 0–100 risk score
- `scan_service.py` — persistence + scan workflow
- `rag.py` — RAG retrieval over baseline corpus (Turn 11)
- `llm.py` — AWS Bedrock via LangChain ChatBedrockConverse (Turn 12)

## Files

| File | Purpose |
|------|---------|
| `rules.py` | Security rule definitions + severity weights |
| `scanner.py` | IaCScanner + webhook delivery |
| `risk_scorer.py` | Score calculation and breakdown |
| `scan_service.py` | ScanService coordinating DB + scanner |
| `rag.py` | SecurityBaselineRAG retrieval engine |
| `llm.py` | LLMService for explain + summarize |

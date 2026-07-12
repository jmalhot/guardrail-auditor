# prompts.md — `app/routers/`

> **Vibe Coding Audit Log** · Folder: `app/routers/`  
> **Master log:** [../../prompts.md](../../prompts.md)  
> **Agent guide:** [../../AGENTS.md](../../AGENTS.md)

## Scope

REST API route handlers for scans, uploads, health checks, and dashboard stats.

## Prompts affecting this folder

### Turn 5 — Start Build
**Agent action:** Implemented `scans.py` and `ai.py` routers:
- Scans: health, scans CRUD, upload, dashboard stats
- AI/RAG: `/ai/status`, `/rag/query`, `/findings/{id}/explain`, `/scans/{id}/summarize`

## Files

| File | Purpose |
|------|---------|
| `scans.py` | Scan and dashboard endpoints |
| `ai.py` | RAG query + GenAI explain/summarize endpoints |

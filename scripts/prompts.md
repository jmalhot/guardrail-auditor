# prompts.md — `scripts/`

> **Vibe Coding Audit Log** · Folder: `scripts/`  
> **Master log:** [../prompts.md](../prompts.md)  
> **Agent guide:** [../AGENTS.md](../AGENTS.md)

## Scope

Operational scripts for local development and container startup.

## Prompts affecting this folder

### Turn 6 — Docker & Kubernetes
**Agent action:** Created `docker-entrypoint.sh` to ensure data directories exist in containers.

### Turn 7 — uv + Local Start Script
> pls use uv for dependendy management instead of requirements.txt  
> also make sure you have a script to start this app locally if anyone wants to test it out

**Agent action:** Created `start.sh` — one-command local startup with uv sync, .env bootstrap, and uvicorn.

## Files

| File | Purpose |
|------|---------|
| `start.sh` | Local dev startup (called by root `./start.sh`) |
| `docker-entrypoint.sh` | Container entrypoint for Docker/K8s |

## Usage

```bash
./start.sh          # from project root
# or
./scripts/start.sh
```

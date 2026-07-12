# prompts.md — `app/`

> **Vibe Coding Audit Log** · Folder: `app/`  
> **Master log:** [../prompts.md](../prompts.md)  
> **Agent guide:** [../AGENTS.md](../AGENTS.md)

## Scope

Core application package: FastAPI entrypoint, configuration, database, models, schemas, logging.

## Prompts affecting this folder

### Turn 5 — Start Build
> okay, pls following industry standard for the project... add cloud keys and other variables in .env and .env example

**Agent action:** Created `main.py`, `config.py`, `database.py`, `models.py`, `schemas.py`, `logging_config.py`.

### Turn 7 — uv migration
**Agent action:** pytest config moved to `pyproject.toml`; app runs via `uv run`.

## Files

| File | Purpose |
|------|---------|
| `main.py` | FastAPI app, CORS, routes, dashboard views |
| `config.py` | Pydantic settings from `.env` |
| `database.py` | SQLAlchemy engine + session |
| `models.py` | Scan and Finding ORM models |
| `schemas.py` | API request/response schemas |
| `logging_config.py` | Structured logging setup |

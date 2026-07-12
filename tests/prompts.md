# prompts.md — `tests/`

> **Vibe Coding Audit Log** · Folder: `tests/`  
> **Master log:** [../prompts.md](../prompts.md)  
> **Agent guide:** [../AGENTS.md](../AGENTS.md)

## Scope

Automated test suite for API endpoints and scanner logic.

## Prompts affecting this folder

### Turn 5 — Start Build
**Agent action:** Created pytest suite with API integration tests and scanner unit tests.

### Turn 7 — uv migration
**Agent action:** Tests run via `uv run pytest -v`; in-memory SQLite for test isolation.

## Files

| File | Purpose |
|------|---------|
| `conftest.py` | Path setup + in-memory DB for tests |
| `test_api.py` | Health, scan, upload, dashboard endpoint tests |
| `test_scanner.py` | Rule detection and risk scoring unit tests |

## Run

```bash
uv run pytest -v
# 9 tests passing
```

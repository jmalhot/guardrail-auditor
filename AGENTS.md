# AGENTS.md

Guidance for AI coding agents working in **guardrail-auditor**.

This repo is **Guardrail Auditor**. It owns IaC security scanning, risk scoring, REST API endpoints, SQLite persistence, the web dashboard, sample fixtures, container deployment, Kubernetes manifests, and local startup scripts.

## Project Overview

**Guardrail Auditor** is an Enterprise Security Guardrail Auditor (2026 New Hire Challenge — Project 2):

1. Users enter through the **web dashboard** at `/` or the **OpenAPI docs** at `/docs`.
2. Operators upload Terraform/CloudFormation files or trigger a **sample directory scan**.
3. The **scanner service** evaluates IaC against a 10-rule security baseline.
4. Durable scan results and findings are stored in **SQLite** via SQLAlchemy.
5. The **risk scorer** computes a weighted 0–100 score and severity breakdown.
6. Optional **webhook alerts** fire when risk exceeds `DEFAULT_RISK_THRESHOLD`.
7. Production behavior depends on **Docker**, **Kubernetes**, or local **uvicorn** runtime.

Tech stack:

- **Frontend:** Jinja2 templates + vanilla JS/CSS dashboard (served by FastAPI).
- **Backend:** Python 3.12+ · FastAPI · Pydantic v2 · SQLAlchemy 2.0.
- **Database:** SQLite (default); optional Postgres via Docker Compose profile.
- **Auth:** None in MVP — local/demo deployment only.
- **Storage:** Local filesystem (`data/`, `uploads/`, `logs/`).
- **Notifications:** Optional webhook (`WEBHOOK_URL`) with HMAC signature.
- **GenAI:** AWS Bedrock via LangChain `ChatBedrockConverse` (optional; RAG fallback when disabled).
- **Logging:** Structured JSON/text via `app/logging_config.py`.
- **Rate limiting:** Not implemented in MVP.
- **Billing/Plans:** Not applicable.

## High-Level Repo Map

| Path | Purpose |
| --- | --- |
| `app/` | FastAPI application: config, models, schemas, database, logging. |
| `app/main.py` | App factory, lifespan, CORS, static mounts, dashboard routes. |
| `app/routers/` | REST API handlers (`/api/v1/scans`, health, dashboard stats). |
| `app/services/` | Scanner engine, security rules, risk scoring, scan orchestration. |
| `app/templates/` | Jinja2 HTML for dashboard and scan detail views. |
| `app/static/` | Dashboard CSS/JS assets. |
| `samples/` | Intentionally insecure Terraform and CloudFormation fixtures. |
| `tests/` | pytest API integration tests and scanner unit tests. |
| `scripts/` | `start.sh` local startup, `docker-entrypoint.sh` container bootstrap. |
| `k8/` | Kubernetes namespace, deployment, service, ingress, configmap, secrets. |
| `Dockerfile` | Multi-stage uv-based production image (non-root user). |
| `docker-compose.yml` | Local container orchestration with named volumes. |
| `pyproject.toml` | Dependencies and pytest config (managed by **uv**). |
| `uv.lock` | Locked dependency versions — commit with code changes. |
| `.env.example` | Environment variable template. Keep aligned with `app/config.py`. |
| `start.sh` | One-command local dev startup for reviewers. |
| `prompts.md` | Master vibe coding audit log (root + every folder). |
| `SKILLS.md` | Skills demonstrated in the challenge submission. |
| `SUBMISSION.md` | Final submission checklist and package contents. |
| `PRESENTATION.md` | AI-generated solution presentation deck. |
| `data/`, `logs/`, `uploads/` | Runtime directories — gitignored, created on startup. |
| `.venv/` | uv-managed virtualenv — do not edit manually. |

## Commands

Local dev (recommended):

```bash
./start.sh               # uv sync + uvicorn with hot reload
```

Manual setup:

```bash
uv sync --group dev
cp .env.example .env
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Validation:

```bash
uv run pytest -v         # full test suite (9 tests)
make test
make docker-up           # container smoke test
curl http://localhost:8000/api/v1/health
```

Docker:

```bash
make docker-build
make docker-up
make docker-logs
make docker-down
```

Kubernetes:

```bash
cp k8/secret.yaml.example k8/secret.yaml   # edit SECRET_KEY
make k8-apply
make k8-port-forward
make k8-delete
```

Focused tests:

```bash
uv run pytest tests/test_scanner.py -v
uv run pytest tests/test_api.py::test_sample_scan_finds_issues -v
uv run pytest -k "public_s3" -v
```

## Vibe Coding Workflow Rules

This project follows the **2026 New Hire Vibe Coding Challenge** rules:

- **Architect directs; AI implements.** The human architect provides prompts; the AI agent writes all code and fixes.
- **Maintain `prompts.md`.** After every architect turn, update the master log at root and the relevant folder-level `prompts.md`.
- **No manual code edits** by the architect during the challenge workflow.
- **Human-in-the-loop validation.** Architect reviews, tests, and approves — aligned with Tagle Pioneer profile.

## Agent Workflow Rules

- Do not make code/config/schema/file changes unless the user explicitly asks for implementation or updates.
- User feedback or requested revisions to a proposal are not approval to edit. Wait for explicit approval such as "approve", "proceed", "do it", or "make those changes".
- If the user asks a question or requests analysis, answer in text only.
- Do not introduce changes that only work locally but fail in Docker/Kubernetes runtime.
- Do not add fallback functionality, secondary code paths, silent degradation, compatibility shims, or dual-read/write behavior unless the user explicitly asks for it.
- Do not claim "ready to deploy" unless relevant checks have passed and you say exactly what was run.
- Preserve user changes in the working tree. Do not revert unrelated edits.
- If the working tree contains large or surprising changes, stop and ask before trying to fix or revert them.

## Agent Docs And Skills

- If a code, config, route, or workflow change makes `AGENTS.md` inaccurate, update this guide in the same change.
- Every line in `AGENTS.md` should either guide agent behavior or speed up repo navigation. Avoid duplicate, stale, or conflicting guidance.
- Update the relevant folder-level `prompts.md` when making scoped changes.
- See [SKILLS.md](SKILLS.md) for demonstrated capabilities.

## Engineering Standards

- Prefer clarity and deterministic contracts over clever abstractions.
- Before creating custom implementations, check whether Python stdlib, FastAPI, Pydantic, SQLAlchemy, or existing repo utilities already provide the needed functionality.
- Use strong Pydantic types for API schemas and settings. Avoid untyped dict passthrough in new code.
- Do not encode unresolved domain decisions as maybe-state. If the security rule contract is unclear, stop and ask.
- Before changing shared contracts (schemas, models, rule IDs), inspect actual callers, tests, and persisted data.
- Put defensive validation at API boundaries (file type, upload size, path existence).
- Use purposeful comments to explain non-obvious security rule logic; do not restate obvious code.
- Match existing naming, import style, and layer separation: routers → services → models.

## Critical Rules

### 1. Required env vars must fail clearly

`SECRET_KEY` is required (min 16 chars) via Pydantic `Field`. Do not add silent defaults for secrets.

Bad:

```python
secret_key: str = os.getenv("SECRET_KEY", "")
```

Good — use pydantic-settings in `app/config.py` and let validation fail at startup.

If an env var is optional (e.g. `WEBHOOK_URL`), name it and document the intended default behavior in `.env.example`.

### 2. Use the same runtime locally, in Docker, and in K8s

API behavior must run through `app.main:app` — the same entrypoint in:
- `./start.sh` / `uv run uvicorn`
- `Dockerfile` CMD
- `k8/deployment.yaml`

Do not duplicate scan logic in shell scripts or frontend JS. Dashboard JS calls `/api/v1/*` only.

### 3. Treat the scanner and rules engine as high-risk paths

`app/services/scanner.py`, `app/services/rules.py`, and `app/services/risk_scorer.py` define security findings and scores.

Changes here affect compliance output, risk scores, and webhook alerts. Keep changes narrow and add/update tests in `tests/test_scanner.py`.

### 4. Keep secrets server-side

`SECRET_KEY`, `WEBHOOK_SECRET`, `AWS_*`, and `AZURE_*` belong in `.env`, K8s Secrets, or Docker env — never in static JS, templates, or committed files.

`k8/secret.yaml` is gitignored. Only commit `k8/secret.yaml.example`.

### 5. No cloud dependency in MVP

The app must run fully offline with SQLite and `samples/`. AWS/Azure credentials are optional placeholders for future live validation — do not require them for startup or tests.

### 6. Upload and scan boundaries

- Enforce `MAX_UPLOAD_SIZE_MB` on uploads.
- Allow only `.tf`, `.tfvars`, `.json`, `.yaml`, `.yml`, `.template`.
- Directory scans must validate path existence before scanning.

### 7. Scan completion must be evidence-based

Mark scans complete only after files are parsed and findings persisted. Return actual `findings_count` and `risk_score` from the database — do not fake results in the UI.

### 8. No raw sensitive logging

Never log raw secrets, API keys, webhook signing secrets, or full uploaded IaC content containing credentials.

Prefer scan IDs, rule IDs, file paths, counts, scores, and sanitized error messages.

## Routes and Entrypoints

| Route | Handler | Purpose |
| --- | --- | --- |
| `/` | `app/main.py` | Risk score dashboard |
| `/scans/{id}/view` | `app/main.py` | Scan detail page |
| `/docs` | FastAPI auto | OpenAPI interactive docs |
| `/api/v1/health` | `app/routers/scans.py` | Health check |
| `/api/v1/scans` | `app/routers/scans.py` | List/create scans |
| `/api/v1/scans/{id}` | `app/routers/scans.py` | Scan + findings |
| `/api/v1/scans/upload` | `app/routers/scans.py` | Upload & scan file |
| `/api/v1/dashboard/stats` | `app/routers/scans.py` | Dashboard aggregates |
| `/static/*` | StaticFiles mount | CSS/JS assets |

When adding a new API route, update `app/routers/`, `app/schemas.py`, README API table, and tests.

## Environment Variables

Do not maintain a full env var inventory in this file. Use `.env.example` and `app/config.py` as the source of truth.

When adding, removing, or renaming env vars:

1. Update `app/config.py` (Settings class).
2. Update `.env.example`.
3. Update `k8/configmap.yaml` and/or `k8/secret.yaml.example` if deployed to K8s.
4. Never commit `.env` or `k8/secret.yaml`.

## Testing Guidance

After making any code, config, or rule change, run validation relevant to the scope:

```bash
uv run pytest -v
```

Default validation for scanner, API, or schema changes:

```bash
uv run pytest -v
make docker-up && curl -f http://localhost:8000/api/v1/health && make docker-down
```

If edge cases are not covered, add tests in `tests/test_scanner.py` or `tests/test_api.py` before claiming a behavior change is complete.

Scale coverage to risk:
- **High risk:** new security rules, risk scoring changes, upload validation
- **Medium risk:** new API endpoints, schema changes
- **Low risk:** docs, CSS copy, presentation updates

Only claim Docker/K8s readiness if build/deploy was verified and you state exactly what was run.

## Common Mistakes to Avoid

1. Do not reintroduce `requirements.txt` — use `pyproject.toml` + `uv.lock`.
2. Do not hardcode `localhost:8000` in Python; use `settings.port` or env vars.
3. Do not store scan findings only in memory — persist via SQLAlchemy.
4. Do not duplicate security rules outside `app/services/rules.py`.
5. Do not commit `.env`, `k8/secret.yaml`, `data/`, or `*.db`.
6. Do not break the `./start.sh` one-command reviewer flow.
7. Do not add auth middleware without an explicit user request — MVP is unauthenticated.
8. Do not require AWS/Azure credentials for startup or sample scans.
9. Do not edit `uv.lock` manually — run `uv lock` after dependency changes.
10. Do not forget to update `prompts.md` (root + affected folder) after architect prompts.
11. Do not let optional webhook failures break the core scan flow.
12. Do not put challenge PDF or Tagle PDF secrets in code or config.

## Audit Log

All architect prompts are recorded in:

- **Master log:** [prompts.md](prompts.md)
- **Folder logs:** `prompts.md` in every project directory

When completing a turn, append to the master log and update the relevant folder log.

# Guardrail Auditor

Enterprise Security Guardrail Auditor — a Python API-first service that scans Terraform and CloudFormation infrastructure code against a security baseline, flags high-risk patterns, and presents a **Risk Score** dashboard.

Built for the **2026 New Hire Vibe Coding Challenge** (Project 2).

## Final Submission Checklist

| Item | Status |
|------|--------|
| Tagle.ai Tag summary | ✅ [tagle-assessment-results.pdf](tagle-assessment-results.pdf) · [Profile](https://tagle.ai/type/pioneer/2b86446b25f0) |
| Public GitHub repo | ⬜ Add link after push |
| `prompts.md` audit log | ✅ Root + [every folder](prompts.md#folder-level-audit-logs) |
| **Phase 3 vibe coding** | ✅ [VIBE_CODING.md](VIBE_CODING.md) |
| Presentation deck | ✅ [PRESENTATION.md](PRESENTATION.md) |
| Cloud decommissioned | ✅ No cloud resources used — see [SUBMISSION.md](SUBMISSION.md) |

Full details: [SUBMISSION.md](SUBMISSION.md) · Phase 3: [VIBE_CODING.md](VIBE_CODING.md)

## Skills

See [SKILLS.md](SKILLS.md) for the full breakdown. Highlights:

| Category | Skills |
|----------|--------|
| **Technical** | Python, FastAPI, SQLAlchemy, IaC scanning, **RAG**, **LLM/GenAI**, Docker, Kubernetes, uv, **CI/CD** |
| **Platform** | Guardrails, policy-as-code, zero-cloud FinOps, DevEx (`./start.sh`), **Python SDK** |
| **Vibe Coding (Phase 3)** | Architect-led prompting, no manual edits, full audit trail, timer compliance |
| **Tagle profile** | [The Pioneer · Foundation Starter](https://tagle.ai/type/pioneer/2b86446b25f0) — builder bias, innovation readiness 82 |

## Features

- Scan Terraform (`.tf`) and CloudFormation (`.json`, `.yaml`) files
- 10 built-in security rules (public S3, open SSH, hardcoded secrets, etc.)
- Weighted **Risk Score** (0–100) with severity breakdown
- REST API with OpenAPI docs at `/docs`
- Web dashboard with scan history and findings detail
- SQLite persistence (zero cloud cost)
- Optional webhook alerts when risk exceeds threshold
- **RAG** over security baseline docs for contextual retrieval
- **GenAI** explanations via **AWS Bedrock** (LangChain `ChatBedrockConverse`) with RAG fallback when disabled
- **Python SDK** in `sdk/python/` for API integration
- **CI/CD** via GitHub Actions (pytest + Docker smoke test)
- Environment-based configuration via `.env`

## Quick Start

**One command** (recommended for testers):

```bash
./start.sh
```

This script will:
1. Check that [uv](https://docs.astral.sh/uv/) is installed
2. Copy `.env.example` → `.env` if missing
3. Create `data/`, `uploads/`, `logs/` directories
4. Run `uv sync` to install dependencies
5. Start the dev server with hot reload

Open **http://localhost:8000** for the dashboard, or **http://localhost:8000/docs** for the API.

Click **Run Sample Scan** to scan the included `samples/` directory.

### Manual setup

```bash
# Install uv (if needed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync --group dev

# Configure environment
cp .env.example .env

# Run
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# or
make start
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_ENV` | `development` / `staging` / `production` | `development` |
| `SECRET_KEY` | App secret (min 16 chars) | — |
| `DATABASE_URL` | SQLAlchemy connection string | `sqlite:///./data/guardrail.db` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:8000` |
| `DEFAULT_RISK_THRESHOLD` | Webhook trigger threshold | `70` |
| `WEBHOOK_ENABLED` | Enable simulated alerts | `false` |
| `WEBHOOK_URL` | Webhook endpoint | — |
| `LLM_ENABLED` | Enable AWS Bedrock GenAI | `false` |
| `BEDROCK_MODEL_ID` | Bedrock foundation model ID | `anthropic.claude-sonnet-4-5-20250929-v1:0` |
| `LLM_TEMPERATURE` | Bedrock sampling temperature | `0.2` |
| `LLM_MAX_TOKENS` | Max tokens per response | `500` |
| `AWS_*` | AWS credentials for Bedrock (or use `AWS_PROFILE` / IAM role) | empty |
| `RAG_TOP_K` | RAG chunks retrieved per query | `3` |

**No cloud resources are required.** AWS/Azure keys are optional placeholders for future enhancements.

> **Note:** `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, and `AZURE_OPENAI_*` are not used — GenAI runs on AWS Bedrock via `AWS_*` credentials.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/api/v1/scans` | List recent scans |
| `POST` | `/api/v1/scans` | Scan a directory |
| `GET` | `/api/v1/scans/{id}` | Get scan with findings |
| `POST` | `/api/v1/scans/upload` | Upload & scan a single file |
| `GET` | `/api/v1/dashboard/stats` | Dashboard aggregate stats |
| `GET` | `/api/v1/ai/status` | LLM + RAG configuration status |
| `GET` | `/api/v1/rag/query` | RAG search over security baseline |
| `POST` | `/api/v1/findings/{id}/explain` | AI/RAG explanation for a finding |
| `POST` | `/api/v1/scans/{id}/summarize` | AI/RAG scan summary |

### Example: RAG + AI explain

```bash
# Retrieve baseline context
curl "http://localhost:8000/api/v1/rag/query?q=public%20S3&rule_id=SEC-001"

# Explain a finding (RAG fallback when LLM_ENABLED=false; Bedrock when enabled + creds)
curl -X POST http://localhost:8000/api/v1/findings/1/explain
```

Enable Bedrock in `.env`:
```env
LLM_ENABLED=true
AWS_DEFAULT_REGION=us-east-1
AWS_PROFILE=your-profile   # or AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY
BEDROCK_MODEL_ID=anthropic.claude-sonnet-4-5-20250929-v1:0
```

### Python SDK

```python
from guardrail_client import GuardrailClient

client = GuardrailClient("http://localhost:8000")
scan = client.create_scan("SDK Demo")
print(client.rag_query("open SSH", rule_id="SEC-002"))
print(client.summarize_scan(scan["id"]))
```

See [sdk/python/README.md](sdk/python/README.md).

### Example: Run a scan

```bash
curl -X POST http://localhost:8000/api/v1/scans \
  -H "Content-Type: application/json" \
  -d '{"name": "My Scan", "source_path": "./samples"}'
```

## Security Rules

| Rule ID | Title | Severity |
|---------|-------|----------|
| SEC-001 | Public S3 Bucket ACL | Critical |
| SEC-002 | Unrestricted SSH Access | Critical |
| SEC-003 | Unencrypted S3 Bucket | High |
| SEC-004 | Hardcoded Secrets | Critical |
| SEC-005 | Overly Permissive IAM | Critical |
| SEC-006 | RDS Publicly Accessible | High |
| SEC-007 | Missing CloudTrail | Medium |
| SEC-008 | Open Database Port | Critical |
| SEC-009 | Missing S3 Public Access Block | High |
| SEC-010 | Unencrypted EBS Volume | Medium |

## Testing

```bash
uv run pytest -v
# or
make test
```

## Docker

### Build and run with Docker Compose

```bash
cp .env.example .env   # configure SECRET_KEY and other vars
make docker-up         # build image + start container
make docker-logs       # tail logs
make docker-down       # stop and remove containers
```

Open **http://localhost:8000** once the container is healthy.

### Manual Docker commands

```bash
docker build -t guardrail-auditor:latest .
docker run --rm -p 8000:8000 --env-file .env \
  -v guardrail-data:/app/data guardrail-auditor:latest
```

### Optional Postgres profile

```bash
docker compose --profile postgres up -d
# Set DATABASE_URL=postgresql+psycopg2://guardrail:guardrail@postgres:5432/guardrail in .env
```

## Kubernetes

Manifests live in `k8/`. See [k8/README.md](k8/README.md) for details.

```bash
# 1. Build image and load into cluster (minikube/kind example)
docker build -t guardrail-auditor:latest .
minikube image load guardrail-auditor:latest

# 2. Create secrets from template
cp k8/secret.yaml.example k8/secret.yaml   # edit SECRET_KEY

# 3. Deploy
make k8-apply

# 4. Access locally
make k8-port-forward   # http://localhost:8000
make k8-status         # check pods/services
make k8-delete         # tear down
```

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Pydantic settings (.env)
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic API schemas
│   ├── routers/             # API route handlers
│   ├── services/            # Scanner, rules, risk scoring
│   ├── static/              # Dashboard CSS/JS
│   └── templates/           # Jinja2 HTML templates
├── docs/baseline/           # RAG knowledge base (security baseline)
├── sdk/python/              # Python SDK client
├── .github/workflows/       # CI/CD (pytest + Docker)
├── k8/                      # Kubernetes manifests
├── scripts/                 # Local startup + Docker entrypoint
├── samples/                 # Sample IaC with intentional issues
├── tests/
├── tagle-assessment-results.pdf  # Tagle.ai Pioneer profile export
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml           # Dependencies (managed by uv)
├── uv.lock                  # Locked dependency versions
├── start.sh                 # One-command local startup
├── scripts/start.sh         # Startup script implementation
├── Makefile
├── prompts.md               # Master vibe coding audit log
├── VIBE_CODING.md           # Phase 3 workflow compliance
├── AGENTS.md                # AI agent guidance (repo map, rules, commands)
├── SKILLS.md                # Skills demonstrated
├── SUBMISSION.md            # Final submission checklist
├── PRESENTATION.md          # Solution presentation deck
├── .env.example
└── README.md
```


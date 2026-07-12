# Skills — Guardrail Auditor

> Skills demonstrated in the 2026 New Hire Vibe Coding Challenge (Project 2).

## Technical Skills

| Skill | Application in this project |
|-------|----------------------------|
| **Python / FastAPI** | API-first backend with OpenAPI docs, routers, Pydantic schemas |
| **SQLAlchemy 2.0** | ORM models for scans and findings, SQLite persistence |
| **Security / Compliance** | 10-rule IaC baseline (S3, SG, IAM, RDS, CloudTrail, EBS) |
| **Infrastructure as Code** | Terraform + CloudFormation parsing and sample fixtures |
| **Risk scoring** | Weighted severity model (0–100) with dashboard visualization |
| **12-factor config** | `.env` / `.env.example` via pydantic-settings |
| **Docker** | Multi-stage Dockerfile, non-root user, health checks |
| **Kubernetes** | Deployment, Service, Ingress, ConfigMap, Secret, PVC |
| **uv** | Modern dependency management (`pyproject.toml` + `uv.lock`) |
| **RAG (Retrieval-Augmented Generation)** | Baseline corpus in `docs/baseline/`, keyword retrieval in `app/services/rag.py` |
| **LLM / GenAI** | AWS Bedrock via LangChain `ChatBedrockConverse` with RAG-grounded fallback |
| **Python SDK** | `sdk/python/guardrail_client.py` — thin REST client for all API endpoints |
| **CI/CD** | GitHub Actions — pytest + Docker smoke test on push/PR |
| **Testing** | pytest — 18 tests (API, scanner, RAG, AI, SDK) |

## Platform Engineering Skills

| Skill | Application |
|-------|-------------|
| **FinOps mindset** | Zero cloud cost — local SQLite, no provisioned resources |
| **Guardrails / policy-as-code** | Automated IaC scanning with remediation guidance |
| **Observability patterns** | Health endpoints, structured logging, webhook alerts |
| **DevEx** | `./start.sh` one-command local startup, Makefile targets |
| **Documentation** | README, PRESENTATION.md, k8/README.md, folder-level prompts.md |

## AI / Vibe Coding Skills

| Skill | Application |
|-------|-------------|
| **Architect-led development** | Human defines vision; AI implements all code |
| **Prompt audit trail** | `prompts.md` in root and every folder |
| **Iterative refinement** | Docker → K8s → uv → submission polish via prompts |
| **GenAI product patterns** | RAG retrieval → LLM synthesis → graceful fallback without API keys |

## Tagle.ai Profile Alignment

| Tagle result | Project connection |
|--------------|-------------------|
| **The Pioneer** | Chose to build and ship an MVP rapidly via AI orchestration |
| **Foundation Starter** | Focused on working examples (sample scans, demo dashboard) |
| **Innovation Readiness 82** | Adopted Cursor, uv, Docker, K8s in one session |
| **Catalyst edge** | Persisted through Docker/K8s/uv refactors without manual edits |

## Soft Skills

- **System design** — layered architecture (routers → services → models)
- **Communication** — presentation deck, README, submission checklist
- **Security awareness** — flags public resources, secrets, missing audit logging
- **Pragmatism** — MVP first, optional cloud keys for future enhancement

---

See also: [README.md](README.md) · [PRESENTATION.md](PRESENTATION.md) · [prompts.md](prompts.md)

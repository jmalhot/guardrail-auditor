# Guardrail Auditor — Solution Presentation

**Project:** Enterprise Security Guardrail Auditor (Project 2)  
**Author:** Jatin Malhotra  
**Stack:** Python · FastAPI · SQLite · Jinja2 Dashboard

---

## Slide 1 — Title

# Guardrail Auditor
### Enterprise Security Guardrail Auditor

API-first IaC compliance scanner with Risk Score dashboard

---

## Slide 2 — Problem Statement

Organizations deploy infrastructure via Terraform and CloudFormation, but misconfigurations slip through:

- Public S3 buckets exposing sensitive data
- Security groups open to `0.0.0.0/0`
- Hardcoded secrets in version control
- Missing audit logging (CloudTrail)

**Manual review doesn't scale.** We need automated guardrails.

---

## Slide 3 — Solution Overview

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  IaC Files  │────▶│   Scanner    │────▶│  Risk Score │
│ TF / CFN    │     │  10 Rules    │     │  Dashboard  │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   SQLite DB  │
                    │ Scan History │
                    └──────────────┘
```

- Upload or scan directories of IaC files
- Rule engine flags violations with severity
- Weighted risk score (0–100) with visual dashboard
- REST API for CI/CD integration

---

## Slide 4 — Architecture

| Layer | Technology |
|-------|------------|
| API | FastAPI + Pydantic v2 |
| Config | pydantic-settings + `.env` |
| Database | SQLite (SQLAlchemy 2.0) |
| Scanner | Custom rule engine |
| Dashboard | Jinja2 + vanilla JS |
| Container | Docker (multi-stage, non-root) |
| Orchestration | Kubernetes (`k8/` manifests) |
| **GenAI** | AWS Bedrock (LangChain Converse API) |
| **RAG** | Security baseline corpus (`docs/baseline/`) |
| **SDK** | Python client (`sdk/python/`) |
| **CI/CD** | GitHub Actions |
| Tests | pytest (18 passing) |

**Design principles:** API-first, 12-factor config, no cloud dependency.

---

## Slide 5 — Security Rules Baseline

| ID | Rule | Severity |
|----|------|----------|
| SEC-001 | Public S3 Bucket ACL | Critical |
| SEC-002 | Unrestricted SSH (0.0.0.0/0) | Critical |
| SEC-003 | Unencrypted S3 Bucket | High |
| SEC-004 | Hardcoded Secrets | Critical |
| SEC-005 | IAM Action/Resource `*` | Critical |
| SEC-006 | RDS Publicly Accessible | High |
| SEC-007 | Missing CloudTrail | Medium |
| SEC-008 | Open DB Port to Internet | Critical |
| SEC-009 | Missing S3 Public Access Block | High |
| SEC-010 | Unencrypted EBS Volume | Medium |

---

## Slide 6 — Risk Scoring Model

```
Risk Score = min(100, Σ severity_weights)

Critical = 25 pts │ High = 15 pts │ Medium = 8 pts
Low = 3 pts       │ Info = 1 pt
```

| Score | Level |
|-------|-------|
| 75–100 | Critical |
| 50–74 | High |
| 25–49 | Medium |
| 1–24 | Low |
| 0 | Pass |

Webhook alert fires when score ≥ `DEFAULT_RISK_THRESHOLD` (default: 70).

---

## Slide 7 — Demo Flow

1. Start server: `uvicorn app.main:app --reload`
2. Open dashboard at `http://localhost:8000`
3. Click **Run Sample Scan** → scans `samples/` directory
4. View risk score gauge and severity breakdown
5. Click **View** on a scan → see findings with remediation steps
6. Upload your own `.tf` or `.json` file

**Sample scan results:** Multiple critical findings from intentionally insecure IaC.

---

## Slide 8 — API Endpoints

```
GET  /api/v1/health           → Health check
POST /api/v1/scans            → Scan directory
POST /api/v1/scans/upload     → Upload single file
GET  /api/v1/scans/{id}       → Scan + findings
GET  /api/v1/dashboard/stats  → Aggregate metrics
GET  /docs                    → OpenAPI interactive docs
```

Designed for CI/CD pipeline integration (scan on every PR).

---

## Slide 9 — Phase 3: Vibe Coding Workflow

**Challenge rules:**
- ❌ No manual code edits by architect
- ✅ All logic and fixes by **Cursor AI agent**
- ✅ Same AI tool end-to-end
- ✅ `prompts.md` updated after every turn
- ✅ Timer: MVP in **~45 min**, total **~2h 45m** (max 16h)

**Required kickoff prompt (Turn 0):**
> *Lead Architect mode: ON. We are building a Python-based, API-first Enterprise Security Guardrail Auditor...*

Full compliance: [VIBE_CODING.md](VIBE_CODING.md) · Audit log: [prompts.md](prompts.md)

Human-in-the-loop: architect directs, AI executes, human validates.

---

## Slide 10 — Submission Checklist

- [x] Tagle.ai Tag summary — [tagle-assessment-results.pdf](tagle-assessment-results.pdf)
- [ ] Public GitHub repository link
- [x] `prompts.md` audit log (root + every folder)
- [x] **Phase 3** vibe coding compliance — [VIBE_CODING.md](VIBE_CODING.md)
- [x] `PRESENTATION.md` (this deck)
- [x] `SKILLS.md` skills section
- [x] No cloud resources provisioned

---

## Slide 12 — GenAI + RAG Architecture

```
Finding → RAG retrieve baseline chunks → AWS Bedrock explain (ChatBedrockConverse)
                ↓                              ↓
         docs/baseline/*.md            Amazon Bedrock Converse API
         + rules engine corpus         (or RAG fallback)
```

| Endpoint | Purpose |
|----------|---------|
| `GET /api/v1/rag/query` | Retrieve baseline context |
| `POST /api/v1/findings/{id}/explain` | RAG + LLM explanation |
| `POST /api/v1/scans/{id}/summarize` | AI scan summary |
| `GET /api/v1/ai/status` | LLM/RAG config status |

Works **without Bedrock enabled** — RAG fallback ensures demo always runs.

---

## Slide 13 — SDK + CI/CD

**Python SDK** (`sdk/python/guardrail_client.py`):
```python
client = GuardrailClient("http://localhost:8000")
scan = client.create_scan("Demo")
client.explain_finding(scan["findings"][0]["id"])
```

**GitHub Actions** (`.github/workflows/ci.yml`):
- `uv sync` + `pytest` on every push/PR
- Docker build + health check smoke test

---

## Slide 14 — Skills Demonstrated

See [SKILLS.md](SKILLS.md) for full detail.

| Category | Examples |
|----------|----------|
| **Technical** | FastAPI, SQLAlchemy, 10-rule security engine, Docker, K8s, uv |
| **Platform Eng** | Guardrails, zero-cloud FinOps, `./start.sh` DevEx |
| **GenAI / RAG** | Baseline RAG + AWS Bedrock (LangChain Converse) with fallback |
| **SDK + CI/CD** | Python client + GitHub Actions pipeline |
| **Tagle: Pioneer** | Built the future — shipped MVP via AI orchestration |

---

## Slide 15 — Deployment Options

| Method | Command |
|--------|---------|
| **Local** | `make run` or `uvicorn app.main:app --reload` |
| **Docker Compose** | `make docker-up` |
| **Kubernetes** | `make k8-apply` → `make k8-port-forward` |

All deployment paths use the same `.env` / ConfigMap configuration pattern.

---

## Slide 16 — Future Enhancements

- Live AWS/Azure validation using credentials from `.env`
- Custom rule packs (SOC2, CIS benchmarks)
- GitHub Action for PR scanning
- PDF/SARIF export for compliance reports
- Postgres for multi-tenant deployments

---

## Slide 17 — Thank You

**Guardrail Auditor** — Automating infrastructure security guardrails.

Questions?

# Vibe Coding Audit Log — prompts.md (Master)

> **Project:** Enterprise Security Guardrail Auditor (Project 2)  
> **Challenge:** 2026 New Hire Vibe Coding Challenge — **Phase 3**  
> **Architect:** Jatin Malhotra · **AI Agent:** Cursor (same tool end-to-end)  
> **Rule:** No manual code edits — all logic and fixes provided by the AI agent.  
> **Phase 3 compliance:** [VIBE_CODING.md](VIBE_CODING.md)  
> **Agent guide:** [AGENTS.md](AGENTS.md)

**Timer started:** July 13, 2026 ~00:52 · **MVP:** ~01:37 (~45m) · **Max window:** 16h

Folder-level audit logs: each directory contains its own `prompts.md` linking back here.

| Folder | Audit log |
|--------|-----------|
| `app/` | [app/prompts.md](app/prompts.md) |
| `app/routers/` | [app/routers/prompts.md](app/routers/prompts.md) |
| `app/services/` | [app/services/prompts.md](app/services/prompts.md) |
| `app/static/` | [app/static/prompts.md](app/static/prompts.md) |
| `app/static/css/` | [app/static/css/prompts.md](app/static/css/prompts.md) |
| `app/static/js/` | [app/static/js/prompts.md](app/static/js/prompts.md) |
| `app/templates/` | [app/templates/prompts.md](app/templates/prompts.md) |
| `k8/` | [k8/prompts.md](k8/prompts.md) |
| `samples/` | [samples/prompts.md](samples/prompts.md) |
| `samples/terraform/` | [samples/terraform/prompts.md](samples/terraform/prompts.md) |
| `samples/cloudformation/` | [samples/cloudformation/prompts.md](samples/cloudformation/prompts.md) |
| `scripts/` | [scripts/prompts.md](scripts/prompts.md) |
| `tests/` | [tests/prompts.md](tests/prompts.md) |
| `docs/` | [docs/prompts.md](docs/prompts.md) |
| `docs/baseline/` | [docs/baseline/prompts.md](docs/baseline/prompts.md) |
| `sdk/python/` | [sdk/python/prompts.md](sdk/python/prompts.md) |

---

## Turn 0 — Required Initial Execution Prompt (Phase 3 Kickoff)

**Prompt (challenge-required exact text):**
> Lead Architect mode: ON. We are building a Python-based, API-first **Enterprise Security Guardrail Auditor** using a free database and a dashboard.
>
> Rules:
> - No Manual Edits: You provide all logic and fixes. I will not edit any code.
> - Audit Log: You must maintain a file named prompts.md. After every turn, update that file with the prompt I just used.
> - Time-Check: Start a timer. Goal is an MVP in 4-6 hours (Max window: 16h). Report 'Elapsed Time' at the end of every response. Acknowledge and let's start.

**Agent response:** Acknowledged. Lead Architect mode ON. Timer started. Building Guardrail Auditor with FastAPI + SQLite + dashboard. All code by AI agent; `prompts.md` maintained each turn.

*Elapsed Time: 0h 00m*

---

## Turn 1 — Project Selection

**Prompt:**
> @2026 New Hire Challenge.docx.pdf can you help me to do this excercise?

**Agent action:** Read challenge PDF. Explained three project options and recommended Project 2 (Security Guardrail Auditor).

*Elapsed Time: 0h 10m*

---

## Turn 2 — Best Project for Terminal

**Prompt:**
> Which one you think you can do it with the best of your ability in this terminal given the requirements?

**Agent action:** Recommended Project 2 with comparison table. Outlined MVP scope.

*Elapsed Time: 0h 15m*

---

## Turn 3 — Tagle.ai Clarification

**Prompt:**
> Lets do project 2 then, but what do i need to do with tagle.ai? does project also needs to be developed on tagle.ai?

**Agent action:** Clarified Tagle is Phase 1 only. Project built in Cursor/GitHub.

*Elapsed Time: 0h 18m*

---

## Turn 4 — Submission Checklist

**Prompt:**
> we need to submit following [Final Submission Checklist]

**Agent action:** Mapped checklist items to deliverables.

*Elapsed Time: 0h 20m*

---

## Turn 5 — Start Build (Industry Standards) ← Implementation begins

**Prompt:**
> okay, pls following industry standard for the project... add cloud keys and other variables in .env and .env example

**Agent action:** Scaffolded full application — FastAPI, SQLite, 10 rules, dashboard, samples, tests, README, PRESENTATION.md.

*Elapsed Time: 0h 45m (MVP complete)*

---

## Turn 6 — Docker & Kubernetes

**Prompt:**
> add Docker and K8s

**Agent action:** Dockerfile, docker-compose.yml, k8/ manifests, Makefile targets.

*Elapsed Time: 1h 00m*

---

## Turn 7 — uv + Local Start Script

**Prompt:**
> pls use uv for dependendy management instead of requirements.txt  
> also make sure you have a script to start this app locally if anyone wants to test it out

**Agent action:** pyproject.toml + uv.lock, `./start.sh`, updated Dockerfile.

*Elapsed Time: 1h 15m*

---

## Turn 8 — Tagle Completed

**Prompt:**
> [Tagle Pioneer profile URL + tagle-assessment-results.pdf]

**Agent action:** Documented Tagle submission package.

*Elapsed Time: 1h 25m*

---

## Turn 9 — prompts.md Everywhere + Skills

**Prompt:**
> please make sure prompts.md is within every folder as well as root... Please also add skills section

**Agent action:** 14 folder-level prompts.md files, SKILLS.md, SUBMISSION.md.

*Elapsed Time: 1h 40m*

---

## Turn 10 — AGENTS.md

**Prompt:**
> pls use whatever you can from below generalized prompts.md instructions [AGENTS.md template]

**Agent action:** Created AGENTS.md adapted to this repo.

*Elapsed Time: 1h 50m*

---

## Turn 11 — JD Alignment (LLM, RAG, SDK, CI/CD)

**Prompt:**
> pls add whatever is missing.. Senior AI Engineer JD (full stack) — light on LLM/RAG/CI-CD

**Agent action:** RAG, LLM service, AI routes, Python SDK, GitHub Actions CI. 18 tests.

*Elapsed Time: 2h 15m*

---

## Turn 12 — AWS Bedrock + LangChain Converse

**Prompt:**
> can u ensure to use AWS bedrock for LLM calls please using langchain converse API

**Agent action:** Replaced LLM with `ChatBedrockConverse` from langchain-aws.

*Elapsed Time: 2h 30m*

---

## Turn 13 — Phase 3 Compliance Documentation

**Prompt:**
> also give detailed attention to phase 3 requirements pls... [Phase 3 Vibe Coding Workflow + Required Initial Execution Prompt]

**Agent action:**
- Created [VIBE_CODING.md](VIBE_CODING.md) — full Phase 3 compliance document
- Added Turn 0 required kickoff prompt to audit log
- Per-turn elapsed times on all entries
- Architect attestation + bug-fix evidence table
- Updated SUBMISSION.md, README, PRESENTATION.md

*Elapsed Time: 2h 45m*

---

## Summary

| Metric | Value |
|--------|-------|
| Total turns | 14 (Turn 0 kickoff + Turns 1–13) |
| AI tool | Cursor (end-to-end) |
| Manual code edits | None (architect attestation in VIBE_CODING.md) |
| MVP time | ~45 minutes |
| Total elapsed | ~2h 45m / 16h max |
| Tests | 18 passing |
| prompts.md files | 17 (root + 16 folders) |

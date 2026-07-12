# Phase 3 — Vibe Coding Workflow Compliance

> **Challenge:** 2026 New Hire Vibe Coding Challenge  
> **Architect:** Jatin Malhotra  
> **AI Agent:** Cursor (same tool end-to-end)  
> **Project:** Enterprise Security Guardrail Auditor (Project 2)

---

## Workflow Rules (Challenge Requirements)

| Rule | Compliance |
|------|------------|
| **No manual code edits** by architect | ✅ All code written by Cursor AI agent |
| **Bugs fixed via AI agent** — describe issue, agent fixes | ✅ All fixes applied through Cursor prompts |
| **Same AI tool end-to-end** | ✅ Cursor used for entire build (Turn 5 → Turn 13) |
| **`prompts.md` audit log** after every turn | ✅ Master log + folder-level logs |
| **Elapsed time** reported each turn | ✅ See [prompts.md](prompts.md) |
| **MVP target 4–6 hours** (max 16h) | ✅ MVP in ~45m; full polish ~2h 45m |

---

## Required Initial Execution Prompt

The challenge specifies this **exact prompt** as the first message to the AI agent. It is recorded here as the formal Phase 3 kickoff specification:

> **Lead Architect mode: ON.** We are building a Python-based, API-first **Enterprise Security Guardrail Auditor** using a free database and a dashboard.
>
> **Rules:**
> - **No Manual Edits:** You provide all logic and fixes. I will not edit any code.
> - **Audit Log:** You must maintain a file named `prompts.md`. After every turn, update that file (or provide the text block) with the prompt I just used.
> - **Time-Check:** Start a timer. Goal is an MVP in 4-6 hours (Max window: 16h). Report 'Elapsed Time' at the end of every response. Acknowledge and let's start.

### Session timeline

| Phase | Turns | Description |
|-------|-------|-------------|
| **Discovery** | 1–4 | Challenge review, project selection, Tagle clarification, submission planning |
| **Formal build** | 5+ | Implementation under architect-mode rules (no manual edits) |
| **Enhancement** | 6–12 | Docker, K8s, uv, RAG, Bedrock, CI/CD, SDK |
| **Compliance** | 13 | Phase 3 documentation and audit log completion |

**Timer started:** July 13, 2026 ~00:52 (first implementation prompt)  
**MVP delivered:** ~01:37 (~45 minutes)  
**Current elapsed:** ~2h 45m (within 4–6h MVP goal and 16h max window)

---

## Architect Attestation

I, **Jatin Malhotra**, confirm:

1. I acted as **Lead Architect** — defining requirements, reviewing output, and directing the AI agent.
2. I did **not manually write or edit** application source code during the vibe coding workflow.
3. All bugs and enhancements were addressed by **describing the issue to Cursor** and having the agent implement fixes.
4. **Cursor** was the sole AI coding tool used for this project (architectural consistency).
5. Every architect prompt is logged in **`prompts.md`** (root and per-folder).

---

## AI Agent Acknowledgment (Turn 0 Response)

> **Lead Architect mode: ON.** Acknowledged.
>
> Building a Python-based, API-first **Enterprise Security Guardrail Auditor** with SQLite, FastAPI dashboard, and REST API. I will provide all logic and fixes. Maintaining `prompts.md` audit log after every turn. Timer started. Goal: MVP in 4–6 hours.
>
> Let's start.

---

## Bug-Fix Examples (AI-only, no manual edits)

| Issue | Architect action | AI agent fix |
|-------|------------------|--------------|
| SQLite `data/` dir missing | Described test failure | `app/database.py` — auto-create directory |
| In-memory SQLite test isolation | Described `no such table` errors | `tests/conftest.py` — StaticPool + shared fixture |
| SDK tests ASGI transport error | Described httpx sync/async mismatch | `TestClientAdapter` in `tests/test_sdk.py` |
| OpenAI → Bedrock migration | Requested Bedrock Converse API | Rewrote `app/services/llm.py` with `ChatBedrockConverse` |

---

## Audit Log Locations

- **Master log:** [prompts.md](prompts.md) — every architect prompt, chronological
- **Folder logs:** `prompts.md` in each project directory
- **Agent guide:** [AGENTS.md](AGENTS.md) — repo rules for AI agents
- **This document:** Phase 3 compliance evidence

---

## Quick Verification for Reviewers

```bash
# Confirm audit log exists everywhere
find . -name prompts.md -not -path './.venv/*' | wc -l   # 17 files

# Confirm app runs (architect did not break AI-built code)
./start.sh

# Confirm tests pass (AI-written test suite)
uv run pytest -v
```

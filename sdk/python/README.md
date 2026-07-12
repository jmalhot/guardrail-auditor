# Guardrail Auditor Python SDK

Thin HTTP client for the Guardrail Auditor REST API.

## Usage

```python
from guardrail_client import GuardrailClient

client = GuardrailClient("http://localhost:8000")

print(client.health())
scan = client.create_scan("SDK Demo", source_path="./samples")
print(f"Risk score: {scan['risk_score']}")

# RAG query over security baseline
context = client.rag_query("public S3 bucket", rule_id="SEC-001")
print(context["chunks"][0]["title"])

# AI explanation (LLM if configured, RAG fallback otherwise)
if scan["findings"]:
    explanation = client.explain_finding(scan["findings"][0]["id"])
    print(explanation["explanation"])

summary = client.summarize_scan(scan["id"])
print(summary["summary"])
```

## Install

No separate package publish — copy or import from `sdk/python/`:

```bash
export PYTHONPATH="${PYTHONPATH}:./sdk/python"
python -c "from guardrail_client import GuardrailClient; print(GuardrailClient().health())"
```

## API Coverage

| Method | Endpoint |
|--------|----------|
| `health()` | `GET /api/v1/health` |
| `ai_status()` | `GET /api/v1/ai/status` |
| `create_scan()` | `POST /api/v1/scans` |
| `get_scan()` | `GET /api/v1/scans/{id}` |
| `list_scans()` | `GET /api/v1/scans` |
| `dashboard_stats()` | `GET /api/v1/dashboard/stats` |
| `rag_query()` | `GET /api/v1/rag/query` |
| `explain_finding()` | `POST /api/v1/findings/{id}/explain` |
| `summarize_scan()` | `POST /api/v1/scans/{id}/summarize` |
| `upload_and_scan()` | `POST /api/v1/scans/upload` |

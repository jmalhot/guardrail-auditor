"""Tests for AI endpoints and LLM fallback."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ai_status():
    response = client.get("/api/v1/ai/status")
    assert response.status_code == 200
    data = response.json()
    assert "llm_enabled" in data
    assert data["rag_corpus_chunks"] >= 10
    assert data["llm_provider"] == "aws-bedrock"


def test_rag_query():
    response = client.get("/api/v1/rag/query", params={"q": "public S3 bucket", "rule_id": "SEC-001"})
    assert response.status_code == 200
    data = response.json()
    assert data["chunks"]
    assert data["chunks"][0]["score"] > 0


def test_explain_finding_fallback():
    scan_resp = client.post(
        "/api/v1/scans",
        json={"name": "AI Explain Test", "source_path": "./samples"},
    )
    assert scan_resp.status_code == 201
    scan = scan_resp.json()
    assert scan["findings"]

    finding_id = scan["findings"][0]["id"]
    response = client.post(f"/api/v1/findings/{finding_id}/explain")
    assert response.status_code == 200
    data = response.json()
    assert data["source"] in ("rag-fallback", "aws-bedrock", "llm")
    assert len(data["explanation"]) > 20
    assert data["rag_chunks_used"] >= 1


def test_summarize_scan_fallback():
    scan_resp = client.post(
        "/api/v1/scans",
        json={"name": "AI Summary Test", "source_path": "./samples"},
    )
    scan_id = scan_resp.json()["id"]

    response = client.post(f"/api/v1/scans/{scan_id}/summarize")
    assert response.status_code == 200
    data = response.json()
    assert data["source"] in ("rag-fallback", "aws-bedrock", "llm")
    assert "summary" in data

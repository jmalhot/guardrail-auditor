"""Tests for the Python SDK."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk" / "python"))

from guardrail_client import GuardrailClient

from app.main import app


class _TestClientAdapter:
    """Adapts FastAPI TestClient to the httpx interface used by GuardrailClient."""

    def __init__(self, test_client: TestClient):
        self._test_client = test_client

    def request(self, method: str, url: str, **kwargs):
        path = url.replace("http://test", "")
        handler = getattr(self._test_client, method.lower())
        return handler(path, **kwargs)


@pytest.fixture
def sdk_client():
    adapter = _TestClientAdapter(TestClient(app))
    return GuardrailClient(base_url="http://test", client=adapter)


def test_sdk_health(sdk_client):
    data = sdk_client.health()
    assert data["status"] == "healthy"


def test_sdk_scan_and_rag(sdk_client):
    scan = sdk_client.create_scan("SDK Test", source_path="./samples")
    assert scan["findings_count"] > 0

    rag = sdk_client.rag_query("IAM policy wildcard", rule_id="SEC-005")
    assert rag["chunks"]

    summary = sdk_client.summarize_scan(scan["id"])
    assert summary["summary"]

"""Guardrail Auditor Python SDK — thin client for the REST API."""

from __future__ import annotations

from typing import Any

import httpx


class GuardrailClient:
    """Python SDK for the Guardrail Auditor API."""

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        timeout: float = 30.0,
        client: httpx.Client | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_prefix = "/api/v1"
        self.timeout = timeout
        self._client = client

    def _url(self, path: str) -> str:
        return f"{self.base_url}{self.api_prefix}{path}"

    def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        if self._client is not None:
            return self._client.request(method, self._url(path), **kwargs)
        with httpx.Client(timeout=self.timeout) as client:
            return client.request(method, self._url(path), **kwargs)

    def health(self) -> dict[str, Any]:
        response = self._request("GET", "/health")
        response.raise_for_status()
        return response.json()

    def ai_status(self) -> dict[str, Any]:
        response = self._request("GET", "/ai/status")
        response.raise_for_status()
        return response.json()

    def create_scan(self, name: str, source_path: str = "./samples") -> dict[str, Any]:
        response = self._request("POST", "/scans", json={"name": name, "source_path": source_path})
        response.raise_for_status()
        return response.json()

    def get_scan(self, scan_id: int) -> dict[str, Any]:
        response = self._request("GET", f"/scans/{scan_id}")
        response.raise_for_status()
        return response.json()

    def list_scans(self, limit: int = 20) -> list[dict[str, Any]]:
        response = self._request("GET", "/scans", params={"limit": limit})
        response.raise_for_status()
        return response.json()

    def dashboard_stats(self) -> dict[str, Any]:
        response = self._request("GET", "/dashboard/stats")
        response.raise_for_status()
        return response.json()

    def rag_query(self, query: str, rule_id: str | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"q": query}
        if rule_id:
            params["rule_id"] = rule_id
        response = self._request("GET", "/rag/query", params=params)
        response.raise_for_status()
        return response.json()

    def explain_finding(self, finding_id: int) -> dict[str, Any]:
        response = self._request("POST", f"/findings/{finding_id}/explain")
        response.raise_for_status()
        return response.json()

    def summarize_scan(self, scan_id: int) -> dict[str, Any]:
        response = self._request("POST", f"/scans/{scan_id}/summarize")
        response.raise_for_status()
        return response.json()

    def upload_and_scan(self, name: str, file_path: str) -> dict[str, Any]:
        with open(file_path, "rb") as handle:
            response = self._request(
                "POST",
                "/scans/upload",
                params={"name": name},
                files={"file": handle},
            )
        response.raise_for_status()
        return response.json()

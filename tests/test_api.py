"""Tests for the security guardrail auditor."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_sample_scan_finds_issues():
    response = client.post(
        "/api/v1/scans",
        json={"name": "Test Sample Scan", "source_path": "./samples"},
    )
    assert response.status_code == 201
    scan = response.json()
    assert scan["findings_count"] > 0
    assert scan["risk_score"] > 0
    assert len(scan["findings"]) > 0


def test_upload_scan():
    tf_content = 'resource "aws_s3_bucket" "test" { acl = "public-read" }'
    response = client.post(
        "/api/v1/scans/upload?name=Upload%20Test",
        files={"file": ("test.tf", tf_content, "text/plain")},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["scan"]["findings_count"] >= 1


def test_dashboard_stats():
    client.post(
        "/api/v1/scans",
        json={"name": "Stats Scan", "source_path": "./samples"},
    )
    response = client.get("/api/v1/dashboard/stats")
    assert response.status_code == 200
    stats = response.json()
    assert stats["total_scans"] >= 1
    assert "risk_breakdown" in stats

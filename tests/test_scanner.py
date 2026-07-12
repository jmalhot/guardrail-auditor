"""Tests for risk scoring and scanner rules."""

from pathlib import Path

from app.services.risk_scorer import compute_risk_score, risk_level
from app.services.scanner import IaCScanner


def test_scanner_detects_public_s3():
    scanner = IaCScanner()
    content = 'resource "aws_s3_bucket" "bad" { acl = "public-read" }'
    findings = scanner.scan_content("bad.tf", content)
    rule_ids = {f.rule_id for f in findings}
    assert "SEC-001" in rule_ids


def test_scanner_detects_open_ssh():
    scanner = IaCScanner()
    content = """
resource "aws_security_group" "web" {
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
"""
    findings = scanner.scan_content("sg.tf", content)
    assert any(f.rule_id == "SEC-002" for f in findings)


def test_directory_scan_samples():
    scanner = IaCScanner()
    samples = Path("./samples")
    findings, files = scanner.scan_directory(samples)
    assert files >= 2
    assert len(findings) >= 5


def test_risk_score_capped_at_100():
    from app.services.rules import RawFinding

    findings = [
        RawFinding("SEC-001", "t", "d", "critical", "r", "n", "f", 1, "fix")
        for _ in range(10)
    ]
    assert compute_risk_score(findings) == 100.0


def test_risk_level_labels():
    assert risk_level(80) == "critical"
    assert risk_level(0) == "pass"


def test_secure_logging_no_sec001_false_positives():
    """Compliant sample must not flag private ACL or public-access-block settings."""
    scanner = IaCScanner()
    content = Path("./samples/terraform/secure_logging.tf").read_text()
    findings = scanner.scan_content("secure_logging.tf", content)
    rule_ids = {f.rule_id for f in findings}
    assert "SEC-001" not in rule_ids
    assert compute_risk_score(findings) == 0.0


def test_secure_configs_not_flagged():
    scanner = IaCScanner()
    cases = [
        ('ebs_ok.tf', 'resource "aws_ebs_volume" "x" { encrypted = true }', "SEC-010"),
        ('rds_ok.tf', 'resource "aws_db_instance" "x" { publicly_accessible = false }', "SEC-006"),
        ('s3_private.tf', 'resource "aws_s3_bucket" "x" { acl = "private" }', "SEC-001"),
    ]
    for filename, content, rule_id in cases:
        findings = scanner.scan_content(filename, content)
        assert rule_id not in {f.rule_id for f in findings}, f"{filename} wrongly flagged {rule_id}"


def test_unsafe_configs_still_flagged():
    scanner = IaCScanner()
    cases = [
        ('ebs_bad.tf', 'resource "aws_ebs_volume" "x" { encrypted = false }', "SEC-010"),
        ('rds_bad.tf', 'resource "aws_db_instance" "x" { publicly_accessible = true }', "SEC-006"),
        ('s3_public.tf', 'resource "aws_s3_bucket" "x" { acl = "public-read" }', "SEC-001"),
    ]
    for filename, content, rule_id in cases:
        findings = scanner.scan_content(filename, content)
        assert rule_id in {f.rule_id for f in findings}, f"{filename} should flag {rule_id}"

import hashlib
import hmac
import json
import logging
import re
from pathlib import Path

import httpx

from app.config import get_settings
from app.services.rules import RawFinding

logger = logging.getLogger(__name__)


class IaCScanner:
    """Scans Terraform and CloudFormation files against the security baseline."""

    TERRAFORM_EXTENSIONS = {".tf", ".tfvars"}
    CLOUDFORMATION_EXTENSIONS = {".json", ".yaml", ".yml", ".template"}

    def scan_directory(self, directory: Path) -> tuple[list[RawFinding], int]:
        from app.services.rules import SECURITY_BASELINE

        findings: list[RawFinding] = []
        files_scanned = 0

        if not directory.exists():
            raise FileNotFoundError(f"Scan path not found: {directory}")

        for file_path in sorted(directory.rglob("*")):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() not in (
                self.TERRAFORM_EXTENSIONS | self.CLOUDFORMATION_EXTENSIONS
            ):
                continue

            files_scanned += 1
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            findings.extend(self._scan_file(file_path, content, SECURITY_BASELINE))

        return findings, files_scanned

    def scan_content(
        self, filename: str, content: str, base_path: str = "upload"
    ) -> list[RawFinding]:
        from app.services.rules import SECURITY_BASELINE

        file_path = Path(base_path) / filename
        return self._scan_file(file_path, content, SECURITY_BASELINE)

    def _scan_file(
        self, file_path: Path, content: str, rules: list
    ) -> list[RawFinding]:
        findings: list[RawFinding] = []
        lines = content.splitlines()
        source_type = self._detect_source_type(file_path)

        for rule in rules:
            if file_path.suffix.lower() not in rule.file_extensions:
                continue

            if rule.rule_id == "SEC-003":
                if "aws_s3_bucket" in content and "server_side_encryption_configuration" not in content:
                    findings.append(
                        RawFinding(
                            rule_id=rule.rule_id,
                            title=rule.title,
                            description=rule.description,
                            severity=rule.severity,
                            resource_type=rule.resource_type,
                            resource_name=self._extract_resource_name(content, file_path.name),
                            file_path=str(file_path),
                            line_number=self._find_line(content, "aws_s3_bucket"),
                            remediation=rule.remediation,
                        )
                    )
                continue

            if rule.rule_id == "SEC-007":
                continue  # handled at directory level

            if rule.rule_id == "SEC-009":
                if "aws_s3_bucket" in content and "aws_s3_bucket_public_access_block" not in content:
                    findings.append(
                        RawFinding(
                            rule_id=rule.rule_id,
                            title=rule.title,
                            description=rule.description,
                            severity=rule.severity,
                            resource_type=rule.resource_type,
                            resource_name=self._extract_resource_name(content, file_path.name),
                            file_path=str(file_path),
                            line_number=self._find_line(content, "aws_s3_bucket"),
                            remediation=rule.remediation,
                        )
                    )
                continue

            for line_num, line in enumerate(lines, start=1):
                if not self._line_matches_rule(line, rule, source_type):
                    continue
                if rule.rule_id == "SEC-001" and not self._is_public_s3_acl(line, source_type):
                    continue
                if rule.rule_id == "SEC-004" and self._is_false_positive_secret(line):
                    continue
                if rule.rule_id == "SEC-002" and not self._is_ssh_open(line, content, line_num):
                    continue
                if rule.rule_id == "SEC-006" and not self._is_rds_publicly_accessible(line, source_type):
                    continue
                if rule.rule_id == "SEC-008" and not self._is_db_port_open(line, content, line_num):
                    continue
                if rule.rule_id == "SEC-010" and not self._is_unencrypted_ebs(line, source_type):
                    continue

                findings.append(
                        RawFinding(
                            rule_id=rule.rule_id,
                            title=rule.title,
                            description=rule.description,
                            severity=rule.severity,
                            resource_type=rule.resource_type,
                            resource_name=self._extract_resource_name(content, file_path.name),
                            file_path=str(file_path),
                            line_number=line_num,
                            remediation=rule.remediation,
                            matched_line=line.strip()[:200],
                        )
                    )

        return self._deduplicate(findings)

    def check_cloudtrail_coverage(self, directory: Path, findings: list[RawFinding]) -> list[RawFinding]:
        from app.services.rules import SECURITY_BASELINE

        rule = next(r for r in SECURITY_BASELINE if r.rule_id == "SEC-007")
        has_cloudtrail = False

        for file_path in directory.rglob("*"):
            if not file_path.is_file():
                continue
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            if any(p in content for p in rule.patterns):
                has_cloudtrail = True
                break

        if not has_cloudtrail:
            findings.append(
                RawFinding(
                    rule_id=rule.rule_id,
                    title=rule.title,
                    description=rule.description,
                    severity=rule.severity,
                    resource_type=rule.resource_type,
                    resource_name="account-wide",
                    file_path=str(directory),
                    line_number=None,
                    remediation=rule.remediation,
                )
            )

        return findings

    def _detect_source_type(self, file_path: Path) -> str:
        if file_path.suffix.lower() in self.TERRAFORM_EXTENSIONS:
            return "terraform"
        return "cloudformation"

    def _line_matches_rule(self, line: str, rule, source_type: str) -> bool:
        line_lower = line.lower()
        if rule.rule_id == "SEC-001":
            return self._line_mentions_s3_acl(line, source_type)
        if rule.rule_id == "SEC-006":
            return "publicly_accessible" in line_lower or "publiclyaccessible" in line_lower.replace("_", "")
        if rule.rule_id == "SEC-010":
            return "encrypted" in line_lower

        matches = sum(1 for p in rule.patterns if p.lower() in line_lower)
        if rule.rule_id in ("SEC-002", "SEC-008"):
            return matches >= 2
        if rule.rule_id == "SEC-005":
            return ('"*"' in line or "=*" in line) and ("action" in line_lower or "resource" in line_lower)
        return matches >= 1 and any(p.lower() in line_lower for p in rule.patterns[:2])

    def _line_mentions_s3_acl(self, line: str, source_type: str) -> bool:
        line_lower = line.lower()
        if source_type == "terraform":
            if re.search(r"\b(block_public|ignore_public|restrict_public)", line_lower):
                return False
            return bool(re.search(r"\bacl\b", line_lower)) or "accesscontrol" in line_lower.replace("_", "")
        return "accesscontrol" in line_lower.replace("_", "")

    def _is_public_s3_acl(self, line: str, source_type: str) -> bool:
        public_values = (
            r"public-read-write",
            r"public-read",
            r"publicreadwrite",
            r"publicread",
        )
        if source_type == "terraform":
            match = re.search(r'\bacl\s*=\s*["\']([^"\']+)["\']', line, re.IGNORECASE)
            if match:
                return any(v in match.group(1).lower().replace("-", "") for v in ("publicread", "publicreadwrite"))
            return False
        match = re.search(r'["\']?AccessControl["\']?\s*:\s*["\']([^"\']+)["\']', line, re.IGNORECASE)
        if match:
            normalized = match.group(1).lower().replace("-", "")
            return normalized in ("publicread", "publicreadwrite")
        return any(v.replace("-", "") in line.lower().replace("-", "") for v in public_values)

    def _is_rds_publicly_accessible(self, line: str, source_type: str) -> bool:
        if source_type == "terraform":
            match = re.search(r"publicly_accessible\s*=\s*(true|false)", line, re.IGNORECASE)
            return bool(match and match.group(1).lower() == "true")
        match = re.search(r'["\']?PubliclyAccessible["\']?\s*:\s*(true|false)', line, re.IGNORECASE)
        return bool(match and match.group(1).lower() == "true")

    def _is_unencrypted_ebs(self, line: str, source_type: str) -> bool:
        if source_type == "terraform":
            match = re.search(r"encrypted\s*=\s*(true|false)", line, re.IGNORECASE)
            return bool(match and match.group(1).lower() == "false")
        match = re.search(r'["\']?Encrypted["\']?\s*:\s*(true|false)', line, re.IGNORECASE)
        return bool(match and match.group(1).lower() == "false")

    def _is_false_positive_secret(self, line: str) -> bool:
        benign = ["variable", "description", "type =", "sensitive", "placeholder", "example"]
        return any(b in line.lower() for b in benign)

    def _is_ssh_open(self, line: str, content: str, line_num: int) -> bool:
        context = "\n".join(content.splitlines()[max(0, line_num - 5) : line_num + 5])
        return "22" in context and ("0.0.0.0/0" in context or "::/0" in context)

    def _is_db_port_open(self, line: str, content: str, line_num: int) -> bool:
        context = "\n".join(content.splitlines()[max(0, line_num - 5) : line_num + 5])
        db_ports = ("3306", "5432", "1433")
        return any(p in context for p in db_ports) and "0.0.0.0/0" in context

    def _extract_resource_name(self, content: str, fallback: str) -> str:
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("resource ") or stripped.startswith('"Type"'):
                parts = stripped.replace('"', " ").split()
                if len(parts) >= 2:
                    return parts[1].strip('"')
        return fallback

    def _find_line(self, content: str, needle: str) -> int | None:
        for i, line in enumerate(content.splitlines(), start=1):
            if needle in line:
                return i
        return None

    def _deduplicate(self, findings: list[RawFinding]) -> list[RawFinding]:
        seen: set[tuple] = set()
        unique: list[RawFinding] = []
        for f in findings:
            key = (f.rule_id, f.file_path, f.line_number)
            if key not in seen:
                seen.add(key)
                unique.append(f)
        return unique


async def send_webhook_alert(scan_name: str, risk_score: float, findings_count: int) -> bool:
    settings = get_settings()
    if not settings.webhook_enabled or not settings.webhook_url:
        logger.info("Webhook disabled; skipping alert for scan '%s'", scan_name)
        return False

    payload = {
        "event": "guardrail.scan.completed",
        "scan_name": scan_name,
        "risk_score": risk_score,
        "findings_count": findings_count,
        "status": "alert" if risk_score >= settings.default_risk_threshold else "ok",
    }
    body = json.dumps(payload)
    headers = {"Content-Type": "application/json"}

    if settings.webhook_secret:
        signature = hmac.new(
            settings.webhook_secret.encode(), body.encode(), hashlib.sha256
        ).hexdigest()
        headers["X-Guardrail-Signature"] = signature

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(settings.webhook_url, content=body, headers=headers)
            response.raise_for_status()
        logger.info("Webhook alert sent for scan '%s'", scan_name)
        return True
    except httpx.HTTPError as exc:
        logger.warning("Webhook delivery failed: %s", exc)
        return False

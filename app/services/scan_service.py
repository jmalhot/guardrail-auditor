import logging
from pathlib import Path

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Finding, Scan
from app.schemas import DashboardStats, RiskBreakdown, ScanSummary
from app.services.risk_scorer import compute_risk_breakdown, compute_risk_score
from app.services.scanner import IaCScanner, send_webhook_alert

logger = logging.getLogger(__name__)


class ScanService:
    def __init__(self, db: Session):
        self.db = db
        self.scanner = IaCScanner()
        self.settings = get_settings()

    def run_directory_scan(self, name: str, directory: Path) -> Scan:
        findings_raw, files_scanned = self.scanner.scan_directory(directory)
        findings_raw = self.scanner.check_cloudtrail_coverage(directory, findings_raw)

        risk_score = compute_risk_score(findings_raw)
        source_type = "mixed" if files_scanned else "unknown"

        scan = Scan(
            name=name,
            source_type=source_type,
            source_path=str(directory),
            risk_score=risk_score,
            files_scanned=files_scanned,
            findings_count=len(findings_raw),
        )
        self.db.add(scan)
        self.db.flush()

        for raw in findings_raw:
            self.db.add(
                Finding(
                    scan_id=scan.id,
                    rule_id=raw.rule_id,
                    title=raw.title,
                    description=raw.description,
                    severity=raw.severity,
                    resource_type=raw.resource_type,
                    resource_name=raw.resource_name,
                    file_path=raw.file_path,
                    line_number=raw.line_number,
                    remediation=raw.remediation,
                )
            )

        self.db.commit()
        self.db.refresh(scan)
        logger.info("Scan '%s' completed: score=%.1f findings=%d", name, risk_score, len(findings_raw))
        return scan

    def run_upload_scan(self, name: str, filename: str, content: str) -> Scan:
        findings_raw = self.scanner.scan_content(filename, content)
        risk_score = compute_risk_score(findings_raw)
        ext = Path(filename).suffix.lower()
        source_type = "terraform" if ext in {".tf", ".tfvars"} else "cloudformation"

        scan = Scan(
            name=name,
            source_type=source_type,
            source_path=f"upload://{filename}",
            risk_score=risk_score,
            files_scanned=1,
            findings_count=len(findings_raw),
        )
        self.db.add(scan)
        self.db.flush()

        for raw in findings_raw:
            self.db.add(
                Finding(
                    scan_id=scan.id,
                    rule_id=raw.rule_id,
                    title=raw.title,
                    description=raw.description,
                    severity=raw.severity,
                    resource_type=raw.resource_type,
                    resource_name=raw.resource_name,
                    file_path=raw.file_path,
                    line_number=raw.line_number,
                    remediation=raw.remediation,
                )
            )

        self.db.commit()
        self.db.refresh(scan)
        return scan

    def get_scan(self, scan_id: int) -> Scan | None:
        return self.db.query(Scan).filter(Scan.id == scan_id).first()

    def list_scans(self, limit: int = 20) -> list[Scan]:
        return self.db.query(Scan).order_by(Scan.created_at.desc()).limit(limit).all()

    def get_dashboard_stats(self) -> DashboardStats:
        total_scans = self.db.query(func.count(Scan.id)).scalar() or 0
        avg_score = self.db.query(func.avg(Scan.risk_score)).scalar() or 0.0
        total_findings = self.db.query(func.count(Finding.id)).scalar() or 0

        latest = self.db.query(Scan).order_by(Scan.created_at.desc()).first()
        recent = self.list_scans(limit=5)

        severity_rows = (
            self.db.query(Finding.severity, func.count(Finding.id))
            .group_by(Finding.severity)
            .all()
        )
        breakdown = RiskBreakdown()
        for severity, count in severity_rows:
            key = severity.lower()
            if hasattr(breakdown, key):
                setattr(breakdown, key, count)

        return DashboardStats(
            total_scans=total_scans,
            average_risk_score=round(float(avg_score), 1),
            latest_risk_score=latest.risk_score if latest else None,
            total_findings=total_findings,
            risk_breakdown=breakdown,
            recent_scans=[ScanSummary.model_validate(s) for s in recent],
        )

    async def notify_if_needed(self, scan: Scan) -> bool:
        if scan.risk_score >= self.settings.default_risk_threshold:
            return await send_webhook_alert(scan.name, scan.risk_score, scan.findings_count)
        return False

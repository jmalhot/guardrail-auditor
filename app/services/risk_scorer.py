from app.schemas import RiskBreakdown
from app.services.rules import SEVERITY_WEIGHTS, RawFinding


def compute_risk_score(findings: list[RawFinding]) -> float:
    """Calculate risk score 0-100 based on weighted severity findings."""
    if not findings:
        return 0.0

    raw_score = sum(SEVERITY_WEIGHTS.get(f.severity, 1) for f in findings)
    # Cap at 100; diminishing returns after many findings
    score = min(100.0, raw_score)
    return round(score, 1)


def compute_risk_breakdown(findings: list[RawFinding]) -> RiskBreakdown:
    breakdown = RiskBreakdown()
    for finding in findings:
        severity = finding.severity.lower()
        if severity == "critical":
            breakdown.critical += 1
        elif severity == "high":
            breakdown.high += 1
        elif severity == "medium":
            breakdown.medium += 1
        elif severity == "low":
            breakdown.low += 1
        else:
            breakdown.info += 1
    return breakdown


def risk_level(score: float) -> str:
    if score >= 75:
        return "critical"
    if score >= 50:
        return "high"
    if score >= 25:
        return "medium"
    if score > 0:
        return "low"
    return "pass"

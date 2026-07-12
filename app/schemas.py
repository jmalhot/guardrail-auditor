from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ScanCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    source_path: str | None = None


class FindingOut(BaseModel):
    id: int
    rule_id: str
    title: str
    description: str
    severity: Severity
    resource_type: str
    resource_name: str
    file_path: str
    line_number: int | None
    remediation: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ScanOut(BaseModel):
    id: int
    name: str
    source_type: str
    source_path: str
    status: str
    risk_score: float
    files_scanned: int
    findings_count: int
    created_at: datetime
    findings: list[FindingOut] = []

    model_config = {"from_attributes": True}


class ScanSummary(BaseModel):
    id: int
    name: str
    source_type: str
    risk_score: float
    findings_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class RiskBreakdown(BaseModel):
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    info: int = 0


class DashboardStats(BaseModel):
    total_scans: int
    average_risk_score: float
    latest_risk_score: float | None
    total_findings: int
    risk_breakdown: RiskBreakdown
    recent_scans: list[ScanSummary]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str


class ScanUploadResponse(BaseModel):
    scan: ScanOut
    message: str


class RagChunkOut(BaseModel):
    doc_id: str
    title: str
    content: str
    rule_ids: list[str]
    score: float


class RagQueryResponse(BaseModel):
    query: str
    chunks: list[RagChunkOut]


class AIStatusResponse(BaseModel):
    llm_enabled: bool
    llm_configured: bool
    llm_model: str
    llm_provider: str
    rag_corpus_chunks: int


class FindingExplainResponse(BaseModel):
    finding_id: int
    rule_id: str
    source: str
    model: str | None
    explanation: str
    rag_chunks_used: int
    rag_chunks: list[RagChunkOut]


class ScanSummaryAIResponse(BaseModel):
    scan_id: int
    source: str
    model: str | None
    summary: str

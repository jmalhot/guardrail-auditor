import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import Finding
from app.schemas import (
    AIStatusResponse,
    FindingExplainResponse,
    RagChunkOut,
    RagQueryResponse,
    ScanSummaryAIResponse,
)
from app.services.llm import get_llm_service
from app.services.rag import get_rag
from app.services.scan_service import ScanService

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()


@router.get("/ai/status", response_model=AIStatusResponse)
def ai_status() -> AIStatusResponse:
    rag = get_rag()
    llm = get_llm_service()
    provider = "aws-bedrock"
    return AIStatusResponse(
        llm_enabled=settings.llm_enabled,
        llm_configured=llm.is_configured,
        llm_model=settings.bedrock_model_id,
        llm_provider=provider,
        rag_corpus_chunks=len(rag.chunks),
    )


@router.get("/rag/query", response_model=RagQueryResponse)
def rag_query(
    q: str = Query(min_length=1, description="Search query"),
    rule_id: str | None = Query(default=None, description="Optional rule ID filter"),
    top_k: int | None = Query(default=None, ge=1, le=10),
) -> RagQueryResponse:
    rag = get_rag()
    k = top_k or settings.rag_top_k
    chunks = rag.retrieve(q, rule_id=rule_id, top_k=k)
    return RagQueryResponse(
        query=q,
        chunks=[
            RagChunkOut(
                doc_id=c.doc_id,
                title=c.title,
                content=c.content,
                rule_ids=c.rule_ids,
                score=c.score,
            )
            for c in chunks
        ],
    )


@router.post("/findings/{finding_id}/explain", response_model=FindingExplainResponse)
async def explain_finding(finding_id: int, db: Session = Depends(get_db)) -> FindingExplainResponse:
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Finding not found")

    rag = get_rag()
    query = f"{finding.rule_id} {finding.title} {finding.description}"
    chunks = rag.retrieve(query, rule_id=finding.rule_id, top_k=settings.rag_top_k)

    llm = get_llm_service()
    result = await llm.explain_finding(
        rule_id=finding.rule_id,
        title=finding.title,
        description=finding.description,
        severity=finding.severity,
        remediation=finding.remediation,
        rag_chunks=chunks,
    )

    return FindingExplainResponse(
        finding_id=finding.id,
        rule_id=finding.rule_id,
        source=result["source"],
        model=result.get("model"),
        explanation=result["explanation"],
        rag_chunks_used=result["rag_chunks_used"],
        rag_chunks=[
            RagChunkOut(
                doc_id=c.doc_id,
                title=c.title,
                content=c.content,
                rule_ids=c.rule_ids,
                score=c.score,
            )
            for c in chunks
        ],
    )


@router.post("/scans/{scan_id}/summarize", response_model=ScanSummaryAIResponse)
async def summarize_scan(scan_id: int, db: Session = Depends(get_db)) -> ScanSummaryAIResponse:
    service = ScanService(db)
    scan = service.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")

    findings_payload = [
        {"rule_id": f.rule_id, "title": f.title, "severity": f.severity}
        for f in scan.findings
    ]

    llm = get_llm_service()
    result = await llm.summarize_scan(scan.name, scan.risk_score, findings_payload)

    return ScanSummaryAIResponse(
        scan_id=scan.id,
        source=result["source"],
        model=result.get("model"),
        summary=result["summary"],
    )

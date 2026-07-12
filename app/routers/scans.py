import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app import __version__
from app.config import get_settings
from app.database import get_db
from app.schemas import (
    DashboardStats,
    HealthResponse,
    ScanCreate,
    ScanOut,
    ScanSummary,
    ScanUploadResponse,
)
from app.services.scan_service import ScanService

logger = logging.getLogger(__name__)
router = APIRouter()
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        version=__version__,
        environment=settings.app_env,
    )


@router.get("/scans", response_model=list[ScanSummary])
def list_scans(limit: int = 20, db: Session = Depends(get_db)) -> list[ScanSummary]:
    service = ScanService(db)
    scans = service.list_scans(limit=limit)
    return [ScanSummary.model_validate(s) for s in scans]


@router.get("/scans/{scan_id}", response_model=ScanOut)
def get_scan(scan_id: int, db: Session = Depends(get_db)) -> ScanOut:
    service = ScanService(db)
    scan = service.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")
    return ScanOut.model_validate(scan)


@router.post("/scans", response_model=ScanOut, status_code=status.HTTP_201_CREATED)
async def create_scan(payload: ScanCreate, db: Session = Depends(get_db)) -> ScanOut:
    service = ScanService(db)
    scan_path = Path(payload.source_path or settings.scan_samples_dir)

    try:
        scan = service.run_directory_scan(payload.name, scan_path)
        await service.notify_if_needed(scan)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return ScanOut.model_validate(scan)


@router.post("/scans/upload", response_model=ScanUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_and_scan(
    name: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> ScanUploadResponse:
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename required")

    allowed = {".tf", ".tfvars", ".json", ".yaml", ".yml", ".template"}
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{suffix}'. Allowed: {', '.join(sorted(allowed))}",
        )

    content_bytes = await file.read()
    if len(content_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
        )

    content = content_bytes.decode("utf-8", errors="ignore")
    service = ScanService(db)
    scan = service.run_upload_scan(name, file.filename, content)
    await service.notify_if_needed(scan)

    return ScanUploadResponse(
        scan=ScanOut.model_validate(scan),
        message=f"Scan completed with {scan.findings_count} finding(s)",
    )


@router.get("/dashboard/stats", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)) -> DashboardStats:
    service = ScanService(db)
    return service.get_dashboard_stats()

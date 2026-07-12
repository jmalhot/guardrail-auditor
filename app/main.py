import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import __version__
from app.config import get_settings
from app.database import init_db
from app.logging_config import ensure_data_dirs, setup_logging
from app.routers import ai, scans

logger = logging.getLogger(__name__)
settings = get_settings()

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    ensure_data_dirs()
    init_db()
    logger.info("Starting %s v%s [%s]", settings.app_name, __version__, settings.app_env)
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description="Enterprise Security Guardrail Auditor — API-first IaC compliance scanner",
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scans.router, prefix=settings.api_v1_prefix, tags=["scans"])
app.include_router(ai.router, prefix=settings.api_v1_prefix, tags=["ai-rag"])
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request, "app_name": settings.app_name})


@app.get("/scans/{scan_id}/view", response_class=HTMLResponse, include_in_schema=False)
async def scan_detail_view(scan_id: int, request: Request):
    return templates.TemplateResponse(
        "scan_detail.html",
        {"request": request, "scan_id": scan_id, "app_name": settings.app_name},
    )

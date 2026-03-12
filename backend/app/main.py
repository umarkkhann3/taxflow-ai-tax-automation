import asyncio
import logging
from pathlib import Path

from dotenv import load_dotenv

# Load .env from backend directory so DATABASE_URL is set before db imports
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api import ai, reports, tax_rules, workflows as workflows_api
from .core.config import get_settings
from .db.database import Base, engine
from .models import (  # noqa: F401 — register models with Base
    SalesReport,
    StateRevenueSummary,
    TaxRule,
    Workflow,
    WorkflowLog,
    WorkflowStep,
)

logger = logging.getLogger(__name__)
settings = get_settings()

STARTUP_DB_TIMEOUT_SECONDS = 10


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup if PostgreSQL is available."""
    async def create_tables():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    try:
        await asyncio.wait_for(create_tables(), timeout=STARTUP_DB_TIMEOUT_SECONDS)
        logger.info("Database tables created or already exist.")
    except (OSError, asyncio.TimeoutError) as e:
        logger.warning(
            "Could not connect to PostgreSQL (is it running?): %s. "
            "API endpoints that use the database will fail until the DB is available.",
            e,
        )
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Return 500 as JSON so CORS and error detail are preserved. Always return a body."""
    logger.exception("Unhandled error: %s", exc)
    try:
        detail = str(exc) if exc else "Unknown error"
    except Exception:
        detail = "Unknown error"
    if not detail or not detail.strip():
        detail = "Internal server error"
    return JSONResponse(
        status_code=500,
        content={"detail": detail[:2000]},
        media_type="application/json",
    )


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(
    tax_rules.router,
    prefix="/tax-rules",
    tags=["Tax Rules"],
)
app.include_router(
    reports.router,
    prefix="/reports",
    tags=["Reports"],
)
app.include_router(ai.router, prefix="/ai", tags=["AI"])
app.include_router(workflows_api.router, prefix="/workflows", tags=["Workflows"])


"""
Conclave Backend — Application Entry Point

Creates and configures the FastAPI application using the application factory pattern.
All startup/shutdown lifecycle events are managed here.
"""

import logging
from contextlib import asynccontextmanager
import asyncio
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.database import create_tables, dispose_engine
import app.models  # noqa: F401 — registers all ORM models with Base.metadata
from app.core.exceptions import (
    ConclaveError,
    conclave_exception_handler,
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.core.logging import setup_logging
from app.core.middleware import register_middleware
from app.api.v1.router import router as v1_router

# ── Logging ───────────────────────────────────────────────────────────────────
# Initialize logging before anything else
setup_logging(level=settings.LOG_LEVEL, fmt=settings.LOG_FORMAT)
logger = logging.getLogger(__name__)


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown.
    Everything before `yield` runs on startup; everything after on shutdown.
    """
    logger.info(
        "Starting %s v%s [%s]",
        settings.APP_NAME,
        settings.APP_VERSION,
        settings.APP_ENV,
    )

    # ── Startup ───────────────────────────────────────────────────────────────
    # Create database tables (dev only — use Alembic in production)
    if settings.is_development:
        await create_tables()
        logger.info("Database tables ready")

    logger.info("%s backend is ready to serve requests", settings.APP_NAME)
    from app.services.telemetry import telemetry_service
    # Uncomment to enable telemetry (must be done via user settings in real app)
    # telemetry_service.enable()
    asyncio.create_task(telemetry_service.log_event("app_startup", {"version": "1.0.0"}))
    
    try:
        import sys
        sys.path.append(str(Path(__file__).parent.parent))
        from scripts.seed_demo import seed_demo_data
        asyncio.create_task(seed_demo_data())
    except Exception as e:
        logger.error(f"Failed to seed demo data: {e}")
        
    yield  # ← Application is running

    # ── Shutdown ──────────────────────────────────────────────────────────────
    logger.info("Shutting down %s backend...", settings.APP_NAME)
    await dispose_engine()
    logger.info("Shutdown complete")


# ── Application Factory ───────────────────────────────────────────────────────

def create_application() -> FastAPI:
    """
    Create and configure the FastAPI application.
    Using the factory pattern allows easy testing with different configs.
    """
    app = FastAPI(
        title=f"{settings.APP_NAME} API",
        description=(
            "The Control Plane for AI. "
            "Conclave intelligently orchestrates specialized AI experts, optimizes compute, "
            "validates responses, and explains every decision."
        ),
        version=settings.APP_VERSION,
        docs_url=settings.DOCS_URL if not settings.is_production else None,
        redoc_url=settings.REDOC_URL if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # ── Middleware ────────────────────────────────────────────────────────────
    register_middleware(app)

    # ── Exception Handlers ────────────────────────────────────────────────────
    app.add_exception_handler(ConclaveError, conclave_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # ── Routers ───────────────────────────────────────────────────────────────
    app.include_router(v1_router, prefix=settings.API_V1_PREFIX)

    # ── Root endpoint ─────────────────────────────────────────────────────────
    @app.get("/", include_in_schema=False)
    async def root() -> dict:
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running",
            "docs": settings.DOCS_URL,
        }

    # ── Prometheus Monitoring ─────────────────────────────────────────────────
    from prometheus_fastapi_instrumentator import Instrumentator
    Instrumentator().instrument(app).expose(app, include_in_schema=False, tags=["Monitoring"])

    logger.info("Application factory complete — routes registered")
    return app


# ── Application Instance ──────────────────────────────────────────────────────
app = create_application()
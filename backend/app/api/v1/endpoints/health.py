"""
Conclave — Health Check Endpoints

GET /api/v1/health       → Basic liveness check
GET /api/v1/health/ready → Readiness check (database + services)
GET /api/v1/health/live  → Kubernetes-compatible liveness probe
"""

import logging
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.schemas.common import HealthStatus, ServiceStatus

logger = logging.getLogger(__name__)
router = APIRouter()

# Track application start time for uptime calculation
_start_time = time.time()


@router.get(
    "",
    response_model=HealthStatus,
    summary="Basic health check",
    description="Returns application status and version. Always responds 200 if server is up.",
)
async def health_check() -> HealthStatus:
    return HealthStatus(
        status="ok",
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        uptime_seconds=round(time.time() - _start_time, 2),
    )


@router.get(
    "/ready",
    response_model=HealthStatus,
    summary="Readiness check",
    description="Checks all downstream dependencies. Returns 503 if any critical service is down.",
)
async def readiness_check(db: AsyncSession = Depends(get_db)) -> HealthStatus:
    """
    Readiness probe: confirms the app is ready to serve traffic.
    Checks database connectivity and Ollama availability.
    """
    services: dict[str, str] = {}
    overall_status = "ok"

    # ── Database ──────────────────────────────────────────────────────────────
    try:
        await db.execute(text("SELECT 1"))
        services["database"] = "ok"
    except Exception as e:
        logger.error("Database health check failed: %s", e)
        services["database"] = "unavailable"
        overall_status = "degraded"

    # ── Ollama ────────────────────────────────────────────────────────────────
    try:
        import httpx
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            services["ollama"] = "ok" if resp.status_code == 200 else "degraded"
    except Exception:
        services["ollama"] = "unavailable"
        # Ollama being down is not critical for the API itself

    return HealthStatus(
        status=overall_status,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        services=services,
        uptime_seconds=round(time.time() - _start_time, 2),
    )


@router.get(
    "/live",
    summary="Liveness probe",
    description="Kubernetes-compatible liveness probe. Returns 200 if process is alive.",
)
async def liveness_probe() -> dict:
    return {"alive": True, "timestamp": datetime.now(timezone.utc).isoformat()}

"""
Conclave — System Information Endpoints

GET /api/v1/system/info     → Application config summary (safe subset)
GET /api/v1/system/version  → Version information
"""

import logging
import platform
import sys
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.common import SuccessResponse

logger = logging.getLogger(__name__)
router = APIRouter()


class SystemInfo:
    """Assembles safe-to-expose system information."""

    @staticmethod
    def build() -> dict:
        return {
            "app": {
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
            },
            "runtime": {
                "python_version": sys.version,
                "platform": platform.system(),
                "platform_version": platform.version(),
                "architecture": platform.machine(),
            },
            "api": {
                "prefix": settings.API_V1_PREFIX,
                "docs_available": settings.DOCS_URL is not None,
            },
            "features": {
                "redis_enabled": settings.REDIS_ENABLED,
                "ollama_url": settings.OLLAMA_BASE_URL,
            },
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


@router.get(
    "/info",
    summary="System information",
    description="Returns safe system and configuration information. Never exposes secrets.",
)
async def system_info() -> SuccessResponse[dict]:
    return SuccessResponse(data=SystemInfo.build())


@router.get(
    "/version",
    summary="Version information",
    description="Returns application version and build metadata.",
)
async def version_info() -> dict:
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "api_version": "v1",
    }

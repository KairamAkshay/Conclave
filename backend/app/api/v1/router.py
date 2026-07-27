"""
Conclave — API v1 Main Router

Aggregates all feature routers under the /api/v1 prefix.
Add new feature routers here as phases are implemented.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    analytics,
    chat,
    council,
    environment,
    hardware,
    health,
    intelligence,
    models,
    profiles,
    settings,
    system,
)

router = APIRouter()

# ── Mount Feature Routers ─────────────────────────────────────────────────────
router.include_router(health.router, prefix="/health", tags=["Health"])
router.include_router(system.router, prefix="/system", tags=["System"])
router.include_router(hardware.router, prefix="/hardware", tags=["Hardware"])
router.include_router(council.router, prefix="/council", tags=["Council"])
router.include_router(models.router, prefix="/models", tags=["Models"])
router.include_router(chat.router, prefix="/chat", tags=["Chat"])
router.include_router(settings.router, prefix="/settings", tags=["Settings"])
router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
router.include_router(profiles.router, prefix="/profiles", tags=["Profiles"])
router.include_router(environment.router, prefix="/environment", tags=["Environment"])
router.include_router(intelligence.router, prefix="/intelligence", tags=["Intelligence"])

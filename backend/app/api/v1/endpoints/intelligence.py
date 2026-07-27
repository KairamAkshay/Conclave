"""
Conclave — Intelligence & Diagnostics API Endpoints

GET  /intelligence/health    — Full system health dashboard
POST /intelligence/diagnose  — Run diagnostic checks
POST /intelligence/repair    — Auto-repair detected issues
"""

import logging
from fastapi import APIRouter

from app.schemas.common import SuccessResponse
from app.services.intelligence_health import intelligence_health
from app.services.diagnostics import diagnostics_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", summary="Intelligence health dashboard")
async def get_health():
    report = await intelligence_health.get_health_report()
    return SuccessResponse(data=report.model_dump(), message="Health report generated")


@router.post("/diagnose", summary="Run system diagnostics")
async def run_diagnostics():
    report = await diagnostics_service.run_diagnostics()
    return SuccessResponse(data=report.model_dump(), message="Diagnostics complete")


@router.post("/repair", summary="Auto-repair detected issues")
async def auto_repair():
    actions = await diagnostics_service.auto_repair()
    return SuccessResponse(data={"actions": actions}, message="Repair attempt complete")

"""
Conclave — Environment API Endpoints

GET  /environment/status         — Full environment health check
POST /environment/start-ollama   — Attempt to start Ollama service
GET  /environment/recommendations — Model recommendations based on hardware
"""

import logging
from fastapi import APIRouter

from app.schemas.common import SuccessResponse
from app.services.ollama_guardian import ollama_guardian

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/status", summary="Full environment health check")
async def environment_status():
    status = await ollama_guardian.verify_environment()
    return SuccessResponse(data=status.model_dump(), message="Environment check complete")


@router.post("/start-ollama", summary="Attempt to start Ollama service")
async def start_ollama():
    success = await ollama_guardian.try_start_ollama()
    return SuccessResponse(
        data={"started": success},
        message="Ollama started successfully" if success else "Failed to start Ollama",
    )


@router.get("/recommendations", summary="Model recommendations based on hardware")
async def get_recommendations():
    recs = await ollama_guardian.get_model_recommendations()
    return SuccessResponse(data=recs, message="Recommendations generated")

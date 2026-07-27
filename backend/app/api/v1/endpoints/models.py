"""
Conclave — Models API Endpoints

Handles listing installed models, fetching marketplace recommendations,
streaming model downloads (SSE), and deleting models.
"""

import json
import logging
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.schemas.common import SuccessResponse
from app.schemas.models import MarketplaceModel, ModelPullRequest
from app.services.capability_scorer import capability_scorer
from app.services.hardware_scanner import HardwareScanner
from app.services.ollama_client import ollama_client, OllamaModel

logger = logging.getLogger(__name__)
router = APIRouter()


# Curated list of high-quality open-weight models for the marketplace
MARKETPLACE_CATALOG = [
    {
        "id": "llama3.2:3b",
        "name": "Llama 3.2 (3B)",
        "description": "Meta's highly efficient 3B model. Excellent for general reasoning and fast tasks on edge devices.",
        "developer": "Meta",
        "parameters": "3B",
        "capabilities": ["General", "Fast", "Reasoning"],
        "memory_req_gb": 4.0,
    },
    {
        "id": "llama3.1:8b",
        "name": "Llama 3.1 (8B)",
        "description": "Meta's state-of-the-art 8B model. The gold standard for local, general-purpose intelligence.",
        "developer": "Meta",
        "parameters": "8B",
        "capabilities": ["General", "Reasoning", "Coding", "Function Calling"],
        "memory_req_gb": 8.0,
    },
    {
        "id": "phi3:mini",
        "name": "Phi-3 Mini (3.8B)",
        "description": "Microsoft's small language model with reasoning capabilities rivaling much larger models.",
        "developer": "Microsoft",
        "parameters": "3.8B",
        "capabilities": ["Reasoning", "Fast", "Math"],
        "memory_req_gb": 4.0,
    },
    {
        "id": "mistral:7b",
        "name": "Mistral (7B)",
        "description": "Highly capable 7B model. Fast, uncensored context, excellent for creative tasks.",
        "developer": "Mistral AI",
        "parameters": "7B",
        "capabilities": ["General", "Creative", "Coding"],
        "memory_req_gb": 8.0,
    },
    {
        "id": "qwen2:0.5b",
        "name": "Qwen 2 (0.5B)",
        "description": "Extremely fast and lightweight model for basic tasks and devices with very limited memory.",
        "developer": "Alibaba Cloud",
        "parameters": "0.5B",
        "capabilities": ["Fast", "General"],
        "memory_req_gb": 2.0,
    },
    {
        "id": "deepseek-coder-v2:16b",
        "name": "DeepSeek Coder V2 (16B)",
        "description": "Incredible coding performance for complex development tasks. Requires more memory.",
        "developer": "DeepSeek",
        "parameters": "16B",
        "capabilities": ["Coding", "Reasoning"],
        "memory_req_gb": 16.0,
    },
]


@router.get(
    "/installed",
    response_model=SuccessResponse[list[OllamaModel]],
    summary="List installed models",
)
async def list_installed_models() -> SuccessResponse[list[OllamaModel]]:
    """Get all models currently installed in Ollama."""
    models = await ollama_client.list_models()
    return SuccessResponse(data=models)


@router.get(
    "/marketplace",
    response_model=SuccessResponse[list[MarketplaceModel]],
    summary="Get model marketplace",
)
async def get_marketplace() -> SuccessResponse[list[MarketplaceModel]]:
    """
    Get the curated list of models.
    Dynamically recommends models based on current hardware.
    """
    # 1. Get hardware capabilities to inform recommendations
    scanner = HardwareScanner()
    hw_info = scanner.scan()
    score = capability_scorer.compute(hw_info)
    
    total_ram_gb = hw_info.memory.total_gb
    total_vram_gb = hw_info.gpu.vram_total_gb if hw_info.gpu and hw_info.gpu.available else 0
    
    # Effective memory is RAM (or VRAM if unified, but let's just use RAM as a simple proxy for system capability here)
    available_memory = max(total_ram_gb, total_vram_gb)

    marketplace_models = []
    for item in MARKETPLACE_CATALOG:
        recommended = False
        reason = None
        
        # Simple recommendation logic:
        # If the model needs less memory than we have available (with some buffer), recommend it.
        # But if we have 32GB, don't necessarily recommend the 0.5b one as the "best".
        if available_memory >= item["memory_req_gb"] * 1.5:
            recommended = True
            reason = "Fits comfortably in memory."
            
            # Prefer larger models if hardware is capable
            if available_memory >= 16.0 and item["memory_req_gb"] < 4.0:
                recommended = False
                reason = "Hardware can support more capable models."
        else:
            reason = f"Requires ~{item['memory_req_gb']}GB memory. You have {available_memory:.1f}GB."

        marketplace_models.append(
            MarketplaceModel(
                **item,
                recommended=recommended,
                reason=reason,
            )
        )

    # Sort so recommended ones are first, then by size
    marketplace_models.sort(key=lambda x: (not x.recommended, x.memory_req_gb))

    return SuccessResponse(data=marketplace_models)


@router.post(
    "/pull",
    summary="Pull a model from Ollama (SSE Stream)",
)
async def pull_model(request: ModelPullRequest) -> StreamingResponse:
    """
    Streams the download progress of a model using Server-Sent Events (SSE).
    Frontend should consume this via EventSource.
    """
    status = await ollama_client.get_status()
    if not status.available:
        raise HTTPException(status_code=503, detail="Ollama is not running.")

    async def event_generator() -> AsyncGenerator[str, None]:
        async for chunk in ollama_client.pull_model_stream(request.name):
            # SSE format: data: {json}\n\n
            yield f"data: {json.dumps(chunk)}\n\n"
            
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no", # For Nginx if used
        }
    )


@router.delete(
    "/{model_name:path}",
    response_model=SuccessResponse[bool],
    summary="Delete a model",
)
async def delete_model(model_name: str) -> SuccessResponse[bool]:
    """Delete a model from Ollama."""
    success = await ollama_client.delete_model(model_name)
    if not success:
        raise HTTPException(status_code=500, detail=f"Failed to delete model {model_name}")
    
    return SuccessResponse(data=True, message=f"Model {model_name} deleted successfully.")

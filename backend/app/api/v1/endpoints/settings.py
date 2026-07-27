"""
Settings API endpoints
"""
import logging
from fastapi import APIRouter, HTTPException

from app.schemas.common import SuccessResponse
from app.schemas.settings import (
    ProviderConfig,
    SettingsResponse,
    SettingsUpdateRequest,
    TestProviderRequest,
    TestProviderResponse,
    UserSettings,
)
from app.services.providers.registry import provider_registry
from app.core.config import settings as app_settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Temporary in-memory storage for user preference if no DB is available yet
# In Phase 8, this should ideally hit a proper DB, but we will start simple to unlock the UI.
_IN_MEMORY_PREF = "hybrid"

@router.get("", response_model=SuccessResponse[SettingsResponse])
async def get_settings() -> SuccessResponse[SettingsResponse]:
    providers = []
    
    # We include ollama as a built-in pseudo-provider for the UI
    providers.append(ProviderConfig(
        provider_id="ollama",
        is_configured=True, # Always configured if running locally
    ))

    for p in provider_registry.get_all():
        providers.append(ProviderConfig(
            provider_id=p.id,
            is_configured=p.is_configured(),
        ))
        
    return SuccessResponse(
        data=SettingsResponse(
            providers=providers,
            settings=UserSettings(provider_preference=_IN_MEMORY_PREF)
        ),
        message="Settings retrieved"
    )

@router.put("", response_model=SuccessResponse[SettingsResponse])
async def update_settings(req: SettingsUpdateRequest) -> SuccessResponse[SettingsResponse]:
    global _IN_MEMORY_PREF
    
    if req.provider_preference:
        _IN_MEMORY_PREF = req.provider_preference
        
    if req.api_keys:
        # In a real app, write these to the encrypted database table.
        # For now, we update the pydantic settings object dynamically so the providers pick it up.
        for pid, key in req.api_keys.items():
            if pid == "openai":
                app_settings.OPENAI_API_KEY = key
            elif pid == "anthropic":
                app_settings.ANTHROPIC_API_KEY = key
            elif pid == "google":
                app_settings.GOOGLE_API_KEY = key
            elif pid == "openrouter":
                app_settings.OPENROUTER_API_KEY = key
                
    return await get_settings()


@router.post("/test-provider", response_model=SuccessResponse[TestProviderResponse])
async def test_provider(req: TestProviderRequest) -> SuccessResponse[TestProviderResponse]:
    if req.provider_id == "ollama":
        from app.services.ollama_client import ollama_client
        status = await ollama_client.get_status()
        if status.available:
            return SuccessResponse(data=TestProviderResponse(success=True, message="Connected to Ollama"))
        else:
            return SuccessResponse(data=TestProviderResponse(success=False, message=status.error or "Ollama not available"))
            
    p = provider_registry.get(req.provider_id)
    if not p:
        raise HTTPException(status_code=404, detail="Provider not found")
        
    # If the request provides a key, we need to temporarily inject it to test.
    # A cleaner design would pass the key to test_connection() directly.
    # For now, if provided, we overwrite the settings since the user just typed it in.
    if req.api_key:
        if req.provider_id == "openai":
            app_settings.OPENAI_API_KEY = req.api_key
        elif req.provider_id == "anthropic":
            app_settings.ANTHROPIC_API_KEY = req.api_key
        elif req.provider_id == "google":
            app_settings.GOOGLE_API_KEY = req.api_key
        elif req.provider_id == "openrouter":
            app_settings.OPENROUTER_API_KEY = req.api_key
            
    success = await p.test_connection()
    if success:
        return SuccessResponse(data=TestProviderResponse(success=True, message="Connection successful"))
    else:
        return SuccessResponse(data=TestProviderResponse(success=False, message="Connection failed. Check your API key."))

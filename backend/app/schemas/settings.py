"""
Settings API schemas
"""
from typing import Optional
from pydantic import BaseModel

class ProviderConfig(BaseModel):
    provider_id: str
    api_key: Optional[str] = None
    is_configured: bool
    
class UserSettings(BaseModel):
    provider_preference: str = "hybrid" # local, cloud, hybrid
    
class SettingsResponse(BaseModel):
    providers: list[ProviderConfig]
    settings: UserSettings

class SettingsUpdateRequest(BaseModel):
    provider_preference: Optional[str] = None
    api_keys: Optional[dict[str, str]] = None # provider_id -> api_key

class TestProviderRequest(BaseModel):
    provider_id: str
    api_key: Optional[str] = None # Optional: Use this key to test, or use the configured one if None

class TestProviderResponse(BaseModel):
    success: bool
    message: str

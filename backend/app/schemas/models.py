"""
Conclave — Model Management API Schemas
"""

from typing import Optional
from pydantic import BaseModel


class MarketplaceModel(BaseModel):
    id: str
    name: str
    description: str
    developer: str
    parameters: str
    capabilities: list[str]
    memory_req_gb: float
    recommended: bool = False
    reason: Optional[str] = None


class ModelPullRequest(BaseModel):
    name: str

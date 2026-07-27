"""
Conclave — Profile API Schemas

Schemas for Council Profiles and Workspace Profiles API.
"""

from typing import Optional
from pydantic import BaseModel, Field


class CouncilRoleAssignmentSchema(BaseModel):
    role: str
    model: Optional[str] = None


class CouncilProfileSchema(BaseModel):
    id: str
    name: str
    description: str = ""
    role_assignments: list[CouncilRoleAssignmentSchema] = Field(default_factory=list)
    is_default: bool = False
    workspace_type: Optional[str] = None


class CouncilProfileCreateRequest(BaseModel):
    name: str
    description: str = ""
    role_assignments: list[CouncilRoleAssignmentSchema] = Field(default_factory=list)
    workspace_type: Optional[str] = None


class CouncilProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    role_assignments: Optional[list[CouncilRoleAssignmentSchema]] = None
    workspace_type: Optional[str] = None


class WorkspaceProfileSchema(BaseModel):
    id: str
    name: str
    type: str
    description: str
    council_profile_id: str
    recommended_models: list[str] = Field(default_factory=list)
    settings: dict = Field(default_factory=dict)


class ActiveProfileResponse(BaseModel):
    active_profile_id: str
    profile: CouncilProfileSchema

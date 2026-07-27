"""
Conclave — Profiles API Endpoints

CRUD for Council Profiles and Workspace Profiles.
Allows users to assign models to council roles and switch workspace presets.
"""

import logging
import uuid

from fastapi import APIRouter, HTTPException

from app.schemas.common import SuccessResponse
from app.schemas.profiles import (
    ActiveProfileResponse,
    CouncilProfileCreateRequest,
    CouncilProfileSchema,
    CouncilProfileUpdateRequest,
    WorkspaceProfileSchema,
)
from app.services.council.council_profiles import (
    CouncilProfile,
    CouncilRoleAssignment,
    profile_manager,
)

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Council Profiles ──────────────────────────────────────────────────────────

@router.get(
    "/council",
    response_model=SuccessResponse[list[CouncilProfileSchema]],
    summary="List all Council profiles",
)
async def list_council_profiles() -> SuccessResponse[list[CouncilProfileSchema]]:
    profiles = profile_manager.list_council_profiles()
    schemas = [CouncilProfileSchema.model_validate(p.model_dump()) for p in profiles]
    return SuccessResponse(data=schemas, message="Council profiles retrieved")


@router.get(
    "/council/active",
    response_model=SuccessResponse[ActiveProfileResponse],
    summary="Get the active Council profile",
)
async def get_active_profile() -> SuccessResponse[ActiveProfileResponse]:
    profile = profile_manager.get_active_council_profile()
    schema = CouncilProfileSchema.model_validate(profile.model_dump())
    return SuccessResponse(
        data=ActiveProfileResponse(
            active_profile_id=profile.id,
            profile=schema,
        ),
        message="Active profile retrieved",
    )


@router.put(
    "/council/active/{profile_id}",
    response_model=SuccessResponse[ActiveProfileResponse],
    summary="Set the active Council profile",
)
async def set_active_profile(profile_id: str) -> SuccessResponse[ActiveProfileResponse]:
    if not profile_manager.set_active_council_profile(profile_id):
        raise HTTPException(status_code=404, detail="Profile not found")
    profile = profile_manager.get_active_council_profile()
    schema = CouncilProfileSchema.model_validate(profile.model_dump())
    return SuccessResponse(
        data=ActiveProfileResponse(
            active_profile_id=profile.id,
            profile=schema,
        ),
        message="Active profile updated",
    )


@router.get(
    "/council/{profile_id}",
    response_model=SuccessResponse[CouncilProfileSchema],
    summary="Get a specific Council profile",
)
async def get_council_profile(profile_id: str) -> SuccessResponse[CouncilProfileSchema]:
    profile = profile_manager.get_council_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    schema = CouncilProfileSchema.model_validate(profile.model_dump())
    return SuccessResponse(data=schema, message="Profile retrieved")


@router.post(
    "/council",
    response_model=SuccessResponse[CouncilProfileSchema],
    summary="Create a new Council profile",
)
async def create_council_profile(
    req: CouncilProfileCreateRequest,
) -> SuccessResponse[CouncilProfileSchema]:
    profile = CouncilProfile(
        id=str(uuid.uuid4())[:8],
        name=req.name,
        description=req.description,
        role_assignments=[
            CouncilRoleAssignment(role=ra.role, model=ra.model)
            for ra in req.role_assignments
        ],
        workspace_type=req.workspace_type,
    )
    created = profile_manager.create_council_profile(profile)
    schema = CouncilProfileSchema.model_validate(created.model_dump())
    return SuccessResponse(data=schema, message="Profile created")


@router.put(
    "/council/{profile_id}",
    response_model=SuccessResponse[CouncilProfileSchema],
    summary="Update a Council profile",
)
async def update_council_profile(
    profile_id: str,
    req: CouncilProfileUpdateRequest,
) -> SuccessResponse[CouncilProfileSchema]:
    existing = profile_manager.get_council_profile(profile_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Profile not found")

    update_data = existing.model_dump()
    if req.name is not None:
        update_data["name"] = req.name
    if req.description is not None:
        update_data["description"] = req.description
    if req.role_assignments is not None:
        update_data["role_assignments"] = [ra.model_dump() for ra in req.role_assignments]
    if req.workspace_type is not None:
        update_data["workspace_type"] = req.workspace_type

    updated_profile = CouncilProfile.model_validate(update_data)
    result = profile_manager.update_council_profile(profile_id, updated_profile)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to update profile")
    schema = CouncilProfileSchema.model_validate(result.model_dump())
    return SuccessResponse(data=schema, message="Profile updated")


@router.delete(
    "/council/{profile_id}",
    response_model=SuccessResponse[bool],
    summary="Delete a Council profile",
)
async def delete_council_profile(profile_id: str) -> SuccessResponse[bool]:
    if not profile_manager.delete_council_profile(profile_id):
        raise HTTPException(
            status_code=400,
            detail="Cannot delete this profile (it may be the default or not found)",
        )
    return SuccessResponse(data=True, message="Profile deleted")


# ── Workspace Profiles ────────────────────────────────────────────────────────

@router.get(
    "/workspace",
    response_model=SuccessResponse[list[WorkspaceProfileSchema]],
    summary="List all workspace profile presets",
)
async def list_workspace_profiles() -> SuccessResponse[list[WorkspaceProfileSchema]]:
    profiles = profile_manager.list_workspace_profiles()
    schemas = [WorkspaceProfileSchema.model_validate(p.model_dump()) for p in profiles]
    return SuccessResponse(data=schemas, message="Workspace profiles retrieved")


@router.get(
    "/workspace/{profile_id}",
    response_model=SuccessResponse[WorkspaceProfileSchema],
    summary="Get a workspace profile preset",
)
async def get_workspace_profile(profile_id: str) -> SuccessResponse[WorkspaceProfileSchema]:
    profile = profile_manager.get_workspace_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Workspace profile not found")
    schema = WorkspaceProfileSchema.model_validate(profile.model_dump())
    return SuccessResponse(data=schema, message="Workspace profile retrieved")

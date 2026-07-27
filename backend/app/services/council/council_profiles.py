"""
Conclave — Council Profiles & Workspace Profiles

Manages configurable Council compositions and predefined workspace profiles.
Users can assign specific models to each Council role and save custom profiles.
"""

import logging
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum

logger = logging.getLogger(__name__)


# ── Workspace Profile Types ───────────────────────────────────────────────────

class WorkspaceType(str, Enum):
    CODING = "coding"
    RESEARCH = "research"
    MEDICAL = "medical"
    WRITING = "writing"
    CREATIVE = "creative"
    MATHEMATICS = "mathematics"
    CUSTOM = "custom"


# ── Council Profile Model ────────────────────────────────────────────────────

class CouncilRoleAssignment(BaseModel):
    """Maps a council role to a specific model."""
    role: str
    model: Optional[str] = None  # None = use system default


class CouncilProfile(BaseModel):
    """A saved Council configuration with model assignments per role."""
    id: str
    name: str
    description: str = ""
    role_assignments: list[CouncilRoleAssignment] = Field(default_factory=list)
    is_default: bool = False
    workspace_type: Optional[WorkspaceType] = None

    def get_model_for_role(self, role: str) -> Optional[str]:
        """Get the assigned model for a specific role, or None for default."""
        for assignment in self.role_assignments:
            if assignment.role == role:
                return assignment.model
        return None


# ── Workspace Profile Model ──────────────────────────────────────────────────

class WorkspaceProfile(BaseModel):
    """A predefined workspace profile that loads specific Council, models, and settings."""
    id: str
    name: str
    type: WorkspaceType
    description: str
    council_profile_id: str  # Links to a CouncilProfile
    recommended_models: list[str] = Field(default_factory=list)
    settings: dict = Field(default_factory=dict)


# ── Default Council Profiles ─────────────────────────────────────────────────

_DEFAULT_COUNCIL_ROLES = [
    CouncilRoleAssignment(role="planner"),
    CouncilRoleAssignment(role="researcher"),
    CouncilRoleAssignment(role="coding_expert"),
    CouncilRoleAssignment(role="judge"),
    CouncilRoleAssignment(role="guardian"),
    CouncilRoleAssignment(role="synthesizer"),
]

DEFAULT_PROFILES: list[CouncilProfile] = [
    CouncilProfile(
        id="default",
        name="Default Council",
        description="Balanced Council for general-purpose tasks.",
        role_assignments=_DEFAULT_COUNCIL_ROLES,
        is_default=True,
    ),
    CouncilProfile(
        id="coding",
        name="Coding Council",
        description="Optimized for software development, debugging, and code review.",
        role_assignments=[
            CouncilRoleAssignment(role="planner"),
            CouncilRoleAssignment(role="coding_expert"),
            CouncilRoleAssignment(role="security_expert"),
            CouncilRoleAssignment(role="architect"),
            CouncilRoleAssignment(role="judge"),
            CouncilRoleAssignment(role="guardian"),
            CouncilRoleAssignment(role="synthesizer"),
        ],
        workspace_type=WorkspaceType.CODING,
    ),
    CouncilProfile(
        id="research",
        name="Research Council",
        description="Optimized for deep research, analysis, and information synthesis.",
        role_assignments=[
            CouncilRoleAssignment(role="planner"),
            CouncilRoleAssignment(role="researcher"),
            CouncilRoleAssignment(role="general_expert"),
            CouncilRoleAssignment(role="devils_advocate"),
            CouncilRoleAssignment(role="judge"),
            CouncilRoleAssignment(role="guardian"),
            CouncilRoleAssignment(role="synthesizer"),
        ],
        workspace_type=WorkspaceType.RESEARCH,
    ),
    CouncilProfile(
        id="medical",
        name="Medical Council",
        description="Cautious, evidence-based responses for medical and health queries.",
        role_assignments=[
            CouncilRoleAssignment(role="planner"),
            CouncilRoleAssignment(role="researcher"),
            CouncilRoleAssignment(role="general_expert"),
            CouncilRoleAssignment(role="devils_advocate"),
            CouncilRoleAssignment(role="judge"),
            CouncilRoleAssignment(role="guardian"),
            CouncilRoleAssignment(role="synthesizer"),
        ],
        workspace_type=WorkspaceType.MEDICAL,
    ),
    CouncilProfile(
        id="writing",
        name="Writing Council",
        description="Optimized for content creation, editing, and writing tasks.",
        role_assignments=[
            CouncilRoleAssignment(role="planner"),
            CouncilRoleAssignment(role="general_expert"),
            CouncilRoleAssignment(role="researcher"),
            CouncilRoleAssignment(role="judge"),
            CouncilRoleAssignment(role="synthesizer"),
        ],
        workspace_type=WorkspaceType.WRITING,
    ),
    CouncilProfile(
        id="creative",
        name="Creative Council",
        description="Optimized for brainstorming, ideation, and creative tasks.",
        role_assignments=[
            CouncilRoleAssignment(role="planner"),
            CouncilRoleAssignment(role="general_expert"),
            CouncilRoleAssignment(role="devils_advocate"),
            CouncilRoleAssignment(role="judge"),
            CouncilRoleAssignment(role="synthesizer"),
        ],
        workspace_type=WorkspaceType.CREATIVE,
    ),
    CouncilProfile(
        id="mathematics",
        name="Mathematics Council",
        description="Precision-focused council for mathematical and logical tasks.",
        role_assignments=[
            CouncilRoleAssignment(role="planner"),
            CouncilRoleAssignment(role="coding_expert"),
            CouncilRoleAssignment(role="researcher"),
            CouncilRoleAssignment(role="devils_advocate"),
            CouncilRoleAssignment(role="judge"),
            CouncilRoleAssignment(role="guardian"),
            CouncilRoleAssignment(role="synthesizer"),
        ],
        workspace_type=WorkspaceType.MATHEMATICS,
    ),
]


# ── Default Workspace Profiles ────────────────────────────────────────────────

DEFAULT_WORKSPACE_PROFILES: list[WorkspaceProfile] = [
    WorkspaceProfile(
        id="coding",
        name="Coding",
        type=WorkspaceType.CODING,
        description="Software development, debugging, and code review.",
        council_profile_id="coding",
        recommended_models=["codellama:13b", "llama3.1:8b", "mistral:7b"],
        settings={"temperature": 0.3, "max_council_rounds": 2},
    ),
    WorkspaceProfile(
        id="research",
        name="Research",
        type=WorkspaceType.RESEARCH,
        description="Deep research, analysis, and information synthesis.",
        council_profile_id="research",
        recommended_models=["llama3.1:8b", "mistral:7b"],
        settings={"temperature": 0.5, "max_council_rounds": 2},
    ),
    WorkspaceProfile(
        id="medical",
        name="Medical",
        type=WorkspaceType.MEDICAL,
        description="Evidence-based responses for medical and health queries.",
        council_profile_id="medical",
        recommended_models=["llama3.1:8b", "mistral:7b"],
        settings={"temperature": 0.2, "max_council_rounds": 3},
    ),
    WorkspaceProfile(
        id="writing",
        name="Writing",
        type=WorkspaceType.WRITING,
        description="Content creation, editing, and writing assistance.",
        council_profile_id="writing",
        recommended_models=["llama3.1:8b", "mistral:7b"],
        settings={"temperature": 0.7, "max_council_rounds": 1},
    ),
    WorkspaceProfile(
        id="creative",
        name="Creative",
        type=WorkspaceType.CREATIVE,
        description="Brainstorming, ideation, and creative exploration.",
        council_profile_id="creative",
        recommended_models=["llama3.1:8b", "mistral:7b"],
        settings={"temperature": 0.9, "max_council_rounds": 1},
    ),
    WorkspaceProfile(
        id="mathematics",
        name="Mathematics",
        type=WorkspaceType.MATHEMATICS,
        description="Mathematical reasoning, proofs, and calculations.",
        council_profile_id="mathematics",
        recommended_models=["llama3.1:8b", "codellama:13b"],
        settings={"temperature": 0.1, "max_council_rounds": 2},
    ),
]


# ── Profile Manager (In-Memory) ──────────────────────────────────────────────

class ProfileManager:
    """
    Manages council and workspace profiles.
    Uses in-memory storage; future versions will persist to database.
    """

    def __init__(self) -> None:
        self._council_profiles: dict[str, CouncilProfile] = {
            p.id: p for p in DEFAULT_PROFILES
        }
        self._workspace_profiles: dict[str, WorkspaceProfile] = {
            p.id: p for p in DEFAULT_WORKSPACE_PROFILES
        }
        self._active_council_profile_id: str = "default"

    # ── Council Profiles ──────────────────────────────────────────────────────

    def list_council_profiles(self) -> list[CouncilProfile]:
        return list(self._council_profiles.values())

    def get_council_profile(self, profile_id: str) -> Optional[CouncilProfile]:
        return self._council_profiles.get(profile_id)

    def get_active_council_profile(self) -> CouncilProfile:
        return self._council_profiles.get(
            self._active_council_profile_id,
            self._council_profiles["default"],
        )

    def set_active_council_profile(self, profile_id: str) -> bool:
        if profile_id in self._council_profiles:
            self._active_council_profile_id = profile_id
            logger.info("Active council profile set to: %s", profile_id)
            return True
        return False

    def create_council_profile(self, profile: CouncilProfile) -> CouncilProfile:
        self._council_profiles[profile.id] = profile
        logger.info("Council profile created: %s", profile.id)
        return profile

    def update_council_profile(self, profile_id: str, profile: CouncilProfile) -> Optional[CouncilProfile]:
        if profile_id not in self._council_profiles:
            return None
        profile.id = profile_id
        self._council_profiles[profile_id] = profile
        logger.info("Council profile updated: %s", profile_id)
        return profile

    def delete_council_profile(self, profile_id: str) -> bool:
        if profile_id in {"default"}:
            return False  # Cannot delete default profile
        if profile_id in self._council_profiles:
            del self._council_profiles[profile_id]
            if self._active_council_profile_id == profile_id:
                self._active_council_profile_id = "default"
            logger.info("Council profile deleted: %s", profile_id)
            return True
        return False

    # ── Workspace Profiles ────────────────────────────────────────────────────

    def list_workspace_profiles(self) -> list[WorkspaceProfile]:
        return list(self._workspace_profiles.values())

    def get_workspace_profile(self, profile_id: str) -> Optional[WorkspaceProfile]:
        return self._workspace_profiles.get(profile_id)


# ── Singleton ─────────────────────────────────────────────────────────────────
profile_manager = ProfileManager()

"""
Conclave — Council API Schemas

These are the public API schemas sent to the frontend.
They mirror the internal models but provide a cleaner, API-stable surface.
Updated for v1.1 with Decision Engine, Token Economy, Architect, Guardian,
Synthesizer, and explainability data.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TimelineEvent(BaseModel):
    stage: str
    summary: str
    duration_ms: float
    timestamp: datetime


class TaskPlanSchema(BaseModel):
    task_type: str
    complexity: str
    selected_experts: list[str]
    reasoning: str
    subtasks: list[str]
    model_used: Optional[str]
    duration_ms: float
    fallback_used: bool


class ExpertTurnSchema(BaseModel):
    role: str
    display_name: str
    model_used: str
    content: str
    tokens_generated: Optional[int]
    tokens_input: Optional[int]
    duration_ms: float
    error: Optional[str]


class DevilsAdvocateTurnSchema(BaseModel):
    model_used: str
    content: str
    verdict: str
    duration_ms: float
    error: Optional[str]


class JudgeTurnSchema(BaseModel):
    model_used: str
    synthesis: str
    confidence: float
    reasoning: str
    consensus: bool
    addressed_critiques: str
    duration_ms: float
    error: Optional[str]


# ── New v1.1 Schemas ─────────────────────────────────────────────────────────

class DecisionResultSchema(BaseModel):
    intelligence_level: str
    task_type: str
    domain: str
    complexity: str
    risk: str
    required_experts: list[str]
    skip_council: bool
    reasoning: str
    duration_ms: float


class TokenEconomyResultSchema(BaseModel):
    pipeline_mode: str
    model_recommendation: Optional[str]
    prefer_local: bool
    estimated_token_budget: int
    optimization_reasoning: str
    tokens_saved_estimate: int
    duration_ms: float


class ArchitectDecisionSchema(BaseModel):
    proceed: bool
    simplification: str
    reasoning: str
    architecture_notes: str
    model_used: str
    duration_ms: float
    error: Optional[str]


class GuardianReportSchema(BaseModel):
    approved: bool
    issues: list[str]
    revision_notes: str
    quality_score: float
    iteration: int
    model_used: str
    duration_ms: float
    error: Optional[str]


class ExplainabilitySchema(BaseModel):
    why_this_model: str = ""
    why_this_route: str = ""
    why_these_experts: str = ""
    why_this_confidence: str = ""
    decision_reasoning: str = ""
    token_economy_reasoning: str = ""
    architect_reasoning: str = ""
    guardian_reasoning: str = ""


class DeliberationResponse(BaseModel):
    """Full deliberation output returned to the frontend."""
    session_id: str
    query: str
    started_at: datetime
    
    # Pipeline info
    pipeline_mode: str = "full"
    
    # Environment
    ollama_available: bool
    model_selected: Optional[str]
    total_duration_ms: float
    stage_errors: list[str]
    
    # Core stages
    plan: Optional[TaskPlanSchema] = None
    expert_turns: list[ExpertTurnSchema] = Field(default_factory=list)
    devils_advocate: Optional[DevilsAdvocateTurnSchema] = None
    judge: Optional[JudgeTurnSchema] = None
    
    # New v1.1 stages
    decision: Optional[DecisionResultSchema] = None
    token_economy: Optional[TokenEconomyResultSchema] = None
    architect: Optional[ArchitectDecisionSchema] = None
    guardian: Optional[GuardianReportSchema] = None
    response: Optional[str] = None
    synthesizer_output: Optional[str] = None
    
    # Explainability
    explainability: Optional[ExplainabilitySchema] = None
    
    # Timeline
    timeline: list[TimelineEvent] = Field(default_factory=list)


class DeliberationRequest(BaseModel):
    """Input payload to start a deliberation."""
    query: str
    preferred_model: Optional[str] = None

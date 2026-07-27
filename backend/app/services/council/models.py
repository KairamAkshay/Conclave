"""
Conclave — Council Internal Data Models

Pydantic models representing the state of a deliberation session
as it flows through the full pipeline:

Decision Engine → Token Economy → Router → Architect → Planner → Experts →
Devil's Advocate → Judge → Guardian → Synthesizer

These are internal models — API schemas are in app/schemas/council.py.
"""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from app.services.council.constitution import ExpertRole


# ── Decision Engine Output ────────────────────────────────────────────────────

# (Imported from decision_engine.py: DecisionResult)
# (Imported from token_economy.py: TokenEconomyResult)


# ── Planner Output ────────────────────────────────────────────────────────────

class TaskPlan(BaseModel):
    """Structured plan produced by the Planner agent."""
    task_type: str = Field(..., description="coding|research|security|general|vision|mixed")
    complexity: str = Field(..., description="simple|moderate|complex")
    selected_experts: list[str] = Field(..., description="List of ExpertRole values")
    reasoning: str = Field(..., description="Why these experts were selected")
    subtasks: list[str] = Field(default_factory=list, description="Decomposed subtasks")
    # Set by the engine after parsing
    model_used: Optional[str] = None
    duration_ms: float = 0.0
    fallback_used: bool = False  # True if rule-based fallback was used


# ── Expert Execution ──────────────────────────────────────────────────────────

class ExpertTurn(BaseModel):
    """The result of one expert's deliberation."""
    role: ExpertRole
    display_name: str
    model_used: str
    content: str
    tokens_generated: Optional[int] = None
    tokens_input: Optional[int] = None
    duration_ms: float = 0.0
    error: Optional[str] = None  # Set if expert failed


# ── Devil's Advocate ──────────────────────────────────────────────────────────

class DevilsAdvocateTurn(BaseModel):
    """The Devil's Advocate critique."""
    model_used: str
    content: str
    verdict: str = "UNKNOWN"  # Extracted from content: MAJOR_FLAWS | MINOR_FLAWS | ...
    duration_ms: float = 0.0
    error: Optional[str] = None


# ── Judge Output ──────────────────────────────────────────────────────────────

class JudgeTurn(BaseModel):
    """The Judge's evaluation and synthesis."""
    model_used: str
    raw_output: str  # Full judge response before parsing
    synthesis: str   # The synthesized final answer
    confidence: float = Field(0.5, ge=0.0, le=1.0)
    reasoning: str
    consensus: bool = False
    addressed_critiques: str
    duration_ms: float = 0.0
    error: Optional[str] = None


# ── Explainability ────────────────────────────────────────────────────────────

class ExplainabilityData(BaseModel):
    """Explains every decision made during the deliberation."""
    why_this_model: str = ""
    why_this_route: str = ""
    why_these_experts: str = ""
    why_this_confidence: str = ""
    decision_reasoning: str = ""
    token_economy_reasoning: str = ""
    architect_reasoning: str = ""
    guardian_reasoning: str = ""


# ── Full Deliberation State ───────────────────────────────────────────────────

class DeliberationState(BaseModel):
    """
    Complete state of one Council deliberation.
    Built up incrementally as each stage completes.
    """
    # Identity
    session_id: Optional[str] = None
    query: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # New: Decision Engine & Token Economy
    pipeline_mode: str = "full"  # single | partial | full | critical

    # Stages (None = not yet run)
    plan: Optional[TaskPlan] = None
    expert_turns: list[ExpertTurn] = Field(default_factory=list)
    devils_advocate: Optional[DevilsAdvocateTurn] = None
    judge: Optional[JudgeTurn] = None

    # New stages (stored as dicts to avoid circular imports; typed at API boundary)
    decision: Optional[dict] = None          # DecisionResult.model_dump()
    token_economy: Optional[dict] = None     # TokenEconomyResult.model_dump()
    architect: Optional[dict] = None         # ArchitectDecision.model_dump()
    guardian: Optional[dict] = None          # GuardianReport.model_dump()
    response: Optional[str] = None
    synthesizer_output: Optional[str] = None # Final clean response

    @property
    def final_response(self) -> str:
        if self.response and self.response.strip():
            return self.response
        if self.synthesizer_output and self.synthesizer_output.strip():
            return self.synthesizer_output
        if self.judge and self.judge.synthesis and self.judge.synthesis.strip():
            return self.judge.synthesis
        if self.expert_turns:
            successful = [t for t in self.expert_turns if not t.error and t.content]
            if successful:
                return max(successful, key=lambda t: len(t.content)).content
        return ""

    # Explainability
    explainability: Optional[ExplainabilityData] = None

    # Outcome
    ollama_available: bool = False
    model_selected: Optional[str] = None
    total_duration_ms: float = 0.0
    stage_errors: list[str] = Field(default_factory=list)

    # Timeline (for explainability panel)
    timeline: list[dict] = Field(default_factory=list)

    def add_timeline_event(self, stage: str, summary: str, duration_ms: float = 0.0) -> None:
        self.timeline.append({
            "stage": stage,
            "summary": summary,
            "duration_ms": round(duration_ms, 1),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })


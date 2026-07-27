"""
Conclave — Token Economy Engine

Runs immediately after the Decision Engine to optimize compute allocation
without EVER reducing answer quality.

Responsibilities:
  - Choose the smallest suitable model for the task
  - Avoid unnecessary premium/large models
  - Prefer local models when appropriate
  - Prefer rule-based logic when possible
  - Reduce repeated context, latency, VRAM/RAM usage, unnecessary tokens
  - Configure the pipeline (which stages to run, which to skip)

This engine must NEVER reduce answer quality.
"""

import logging
import time
from typing import Optional

from pydantic import BaseModel, Field

from app.services.council.decision_engine import (
    DecisionResult,
    IntelligenceLevel,
    RiskLevel,
)

logger = logging.getLogger(__name__)


# ── Pipeline Configuration ────────────────────────────────────────────────────

class PipelineConfig(BaseModel):
    """Defines which stages of the council pipeline to execute."""
    run_architect: bool = False
    run_planner: bool = True
    run_experts: bool = True
    run_devils_advocate: bool = True
    run_judge: bool = True
    run_guardian: bool = False
    run_synthesizer: bool = True
    max_experts: int = 3
    parallel_experts: bool = False  # Future: parallel execution if hardware supports it
    max_guardian_iterations: int = 2


class TokenEconomyResult(BaseModel):
    """Output of the Token Economy Engine."""
    pipeline_mode: str = "full"  # single | partial | full | critical
    pipeline_config: PipelineConfig = Field(default_factory=PipelineConfig)
    model_recommendation: Optional[str] = None  # Suggested model override
    prefer_local: bool = True
    estimated_token_budget: int = 0
    optimization_reasoning: str = ""
    tokens_saved_estimate: int = 0
    duration_ms: float = 0.0


# ── Model Size Tiers ─────────────────────────────────────────────────────────

_SMALL_MODELS = ["tinyllama:1.1b", "phi3:mini", "qwen2:0.5b", "gemma2:2b"]
_MEDIUM_MODELS = ["llama3.2:3b", "phi3:3.8b", "mistral:7b-instruct-q4_0"]
_LARGE_MODELS = ["llama3.1:8b", "mistral:7b", "codellama:13b"]
_XL_MODELS = ["llama3.1:70b", "mixtral:8x7b", "codestral:22b"]


# ── Token Economy Engine ─────────────────────────────────────────────────────

class TokenEconomyEngine:
    """
    Optimizes compute allocation without reducing answer quality.
    Takes the Decision Engine output and produces a pipeline configuration
    and model recommendation.
    """

    def optimize(self, decision: DecisionResult) -> TokenEconomyResult:
        """
        Optimize the pipeline based on the decision engine's analysis.
        """
        start = time.perf_counter()

        if decision.skip_council:
            result = self._optimize_single(decision)
        elif decision.intelligence_level == IntelligenceLevel.LOW:
            result = self._optimize_single(decision)
        elif decision.intelligence_level == IntelligenceLevel.MEDIUM:
            result = self._optimize_partial(decision)
        elif decision.intelligence_level == IntelligenceLevel.HIGH:
            result = self._optimize_full(decision)
        elif decision.intelligence_level == IntelligenceLevel.CRITICAL:
            result = self._optimize_critical(decision)
        else:
            result = self._optimize_full(decision)

        result.duration_ms = round((time.perf_counter() - start) * 1000, 1)

        logger.info(
            "Token Economy: mode=%s model=%s budget=%d saved=%d (%.1fms)",
            result.pipeline_mode,
            result.model_recommendation or "default",
            result.estimated_token_budget,
            result.tokens_saved_estimate,
            result.duration_ms,
        )

        return result

    def _optimize_single(self, decision: DecisionResult) -> TokenEconomyResult:
        """Single model, skip council entirely."""
        return TokenEconomyResult(
            pipeline_mode="single",
            pipeline_config=PipelineConfig(
                run_architect=False,
                run_planner=False,
                run_experts=False,
                run_devils_advocate=False,
                run_judge=False,
                run_guardian=False,
                run_synthesizer=False,
                max_experts=0,
            ),
            prefer_local=True,
            estimated_token_budget=500,
            tokens_saved_estimate=3000,
            optimization_reasoning=(
                f"Task classified as '{decision.task_type}' with {decision.intelligence_level.value} "
                "intelligence budget. Direct single-model response is sufficient. "
                "Skipping full council pipeline saves ~3000 tokens."
            ),
        )

    def _optimize_partial(self, decision: DecisionResult) -> TokenEconomyResult:
        """Selected experts only, skip DA and Guardian."""
        max_experts = min(2, len(decision.required_experts))
        return TokenEconomyResult(
            pipeline_mode="partial",
            pipeline_config=PipelineConfig(
                run_architect=False,
                run_planner=True,
                run_experts=True,
                run_devils_advocate=False,
                run_judge=True,
                run_guardian=False,
                run_synthesizer=True,
                max_experts=max_experts,
            ),
            prefer_local=True,
            estimated_token_budget=2000,
            tokens_saved_estimate=1500,
            optimization_reasoning=(
                f"Task classified as '{decision.task_type}' with MEDIUM intelligence budget. "
                f"Running {max_experts} expert(s) with Judge synthesis. "
                "Skipping Devil's Advocate and Guardian to reduce latency."
            ),
        )

    def _optimize_full(self, decision: DecisionResult) -> TokenEconomyResult:
        """Full council pipeline."""
        max_experts = min(3, len(decision.required_experts))
        run_architect = decision.task_type in ("coding", "mixed")
        return TokenEconomyResult(
            pipeline_mode="full",
            pipeline_config=PipelineConfig(
                run_architect=run_architect,
                run_planner=True,
                run_experts=True,
                run_devils_advocate=True,
                run_judge=True,
                run_guardian=True,
                run_synthesizer=True,
                max_experts=max_experts,
            ),
            prefer_local=True,
            estimated_token_budget=4000,
            tokens_saved_estimate=0,
            optimization_reasoning=(
                f"Task classified as '{decision.task_type}' with HIGH intelligence budget. "
                f"Full council pipeline with {max_experts} experts, DA critique, "
                "Judge synthesis, and Guardian validation."
            ),
        )

    def _optimize_critical(self, decision: DecisionResult) -> TokenEconomyResult:
        """Full council + enhanced validation for high-risk tasks."""
        max_experts = min(3, len(decision.required_experts))
        return TokenEconomyResult(
            pipeline_mode="critical",
            pipeline_config=PipelineConfig(
                run_architect=True,
                run_planner=True,
                run_experts=True,
                run_devils_advocate=True,
                run_judge=True,
                run_guardian=True,
                run_synthesizer=True,
                max_experts=max_experts,
                max_guardian_iterations=3,  # Extra validation rounds for critical tasks
            ),
            prefer_local=False,  # Allow cloud models for critical tasks
            estimated_token_budget=6000,
            tokens_saved_estimate=0,
            optimization_reasoning=(
                f"CRITICAL task in '{decision.domain}' domain with {decision.risk.value} risk. "
                f"Full council pipeline with enhanced Guardian validation (3 iterations). "
                "Cloud models permitted for maximum quality."
            ),
        )


# ── Singleton ─────────────────────────────────────────────────────────────────
token_economy_engine = TokenEconomyEngine()

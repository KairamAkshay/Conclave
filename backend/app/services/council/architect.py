"""
Conclave — Architect Agent

Runs BEFORE expert execution as a pre-execution gate.
Prevents unnecessary implementation by checking whether
simpler solutions exist before committing to full expert execution.

Checks (in order):
  1. Does this need to exist?
  2. Can existing code solve it?
  3. Can the standard library solve it?
  4. Can the framework solve it?
  5. Can an installed dependency solve it?
  6. Can this implementation be simplified?
"""

import logging
import time
from typing import Optional

from pydantic import BaseModel, Field

from app.services.council.constitution import ExpertRole, get_system_prompt
from app.services.router.client import ChatMessage, InferenceClient

logger = logging.getLogger(__name__)


class ArchitectDecision(BaseModel):
    """Output of the Architect's analysis."""
    proceed: bool = True  # True = continue to experts, False = simplified path available
    simplification: str = ""  # Simplified approach description, if any
    reasoning: str = ""
    architecture_notes: str = ""  # Guidance for experts
    model_used: str = ""
    duration_ms: float = 0.0
    error: Optional[str] = None


class ArchitectAgent:
    """
    Pre-execution gate that evaluates whether full expert execution
    is warranted or if a simpler path exists.
    """

    def __init__(self, client: InferenceClient) -> None:
        self.client = client

    async def evaluate(
        self,
        query: str,
        model: str,
        task_type: str = "general",
        selected_experts: list[str] | None = None,
    ) -> ArchitectDecision:
        """
        Evaluate whether the task needs full expert execution.
        Returns an ArchitectDecision.
        """
        start = time.perf_counter()

        system = get_system_prompt(ExpertRole.ARCHITECT)
        expert_context = ""
        if selected_experts:
            expert_context = f"\nSelected experts: {', '.join(selected_experts)}"

        prompt = (
            f"Task type: {task_type}{expert_context}\n\n"
            f"User query:\n{query}\n\n"
            "Evaluate this task. Should it proceed to full expert execution, "
            "or is there a simpler path?"
        )

        try:
            response = await self.client.generate(
                model=model,
                prompt=prompt,
                system=system,
                temperature=0.2,
                task_type="architect",
            )

            duration_ms = (time.perf_counter() - start) * 1000
            parsed = self._parse_response(response)

            logger.info(
                "Architect: proceed=%s (%.1fms)",
                parsed["proceed"], duration_ms,
            )

            return ArchitectDecision(
                proceed=parsed["proceed"],
                simplification=parsed["simplification"],
                reasoning=parsed["reasoning"],
                architecture_notes=parsed["architecture_notes"],
                model_used=model,
                duration_ms=round(duration_ms, 1),
            )

        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.warning("Architect failed, defaulting to proceed: %s", e)
            # On failure, always proceed — never block execution due to Architect error
            return ArchitectDecision(
                proceed=True,
                reasoning="Architect evaluation failed; proceeding with full execution.",
                model_used=model,
                duration_ms=round(duration_ms, 1),
                error=str(e),
            )

    @staticmethod
    def _parse_response(response: str) -> dict:
        """Parse the Architect's structured response."""
        import re

        def extract(label: str) -> str:
            pattern = rf"{label}:\s*(.+?)(?=\n[A-Z_]+:|$)"
            match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
            return match.group(1).strip() if match else ""

        proceed_str = extract("PROCEED")
        proceed = proceed_str.upper().strip() not in {"NO", "FALSE", "0"}

        return {
            "proceed": proceed,
            "simplification": extract("SIMPLIFICATION") or "None",
            "reasoning": extract("REASONING") or response[:200],
            "architecture_notes": extract("ARCHITECTURE_NOTES") or "",
        }

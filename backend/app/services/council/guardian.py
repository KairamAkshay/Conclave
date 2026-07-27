"""
Conclave — Guardian Agent

Runs AFTER the Judge. No response reaches the user until Guardian approval.
Validates the synthesized response against quality criteria and can
send work back for revision.

Checks:
  1. Necessary? 2. Reusable? 3. Standard library? 4. Native feature?
  5. Existing dependency? 6. Duplicate logic? 7. Simpler implementation?
  8. Maintainability? 9. Performance?

If any check fails, returns work to the responsible expert.
Implements a retry loop capped at max_iterations to prevent infinite loops.
"""

import logging
import re
import time
from typing import Optional

from pydantic import BaseModel, Field

from app.services.council.constitution import ExpertRole, get_system_prompt
from app.services.router.client import ChatMessage, InferenceClient

logger = logging.getLogger(__name__)


class GuardianReport(BaseModel):
    """Output of the Guardian's validation."""
    approved: bool = True
    issues: list[str] = Field(default_factory=list)
    revision_notes: str = ""
    quality_score: float = Field(0.8, ge=0.0, le=1.0)
    iteration: int = 1  # Which iteration this report is from
    model_used: str = ""
    duration_ms: float = 0.0
    error: Optional[str] = None


class GuardianAgent:
    """
    Post-Judge validation gate. Validates the synthesized response
    and can request revisions. Capped at max_iterations.
    """

    def __init__(self, client: InferenceClient) -> None:
        self.client = client

    async def validate(
        self,
        original_query: str,
        synthesis: str,
        model: str,
        task_type: str = "general",
        iteration: int = 1,
    ) -> GuardianReport:
        """
        Validate a synthesized response.
        Returns a GuardianReport indicating approval or rejection.
        """
        start = time.perf_counter()

        system = get_system_prompt(ExpertRole.GUARDIAN)
        prompt = (
            f"Original query:\n{original_query}\n\n"
            f"Task type: {task_type}\n"
            f"Iteration: {iteration}\n\n"
            f"Synthesized response to validate:\n{synthesis}\n\n"
            "Validate this response against all Guardian criteria."
        )

        try:
            response = await self.client.generate(
                model=model,
                prompt=prompt,
                system=system,
                temperature=0.2,
                task_type="guardian",
            )

            duration_ms = (time.perf_counter() - start) * 1000
            parsed = self._parse_response(response)

            logger.info(
                "Guardian: approved=%s quality=%.2f issues=%d iteration=%d (%.1fms)",
                parsed["approved"], parsed["quality_score"],
                len(parsed["issues"]), iteration, duration_ms,
            )

            return GuardianReport(
                approved=parsed["approved"],
                issues=parsed["issues"],
                revision_notes=parsed["revision_notes"],
                quality_score=parsed["quality_score"],
                iteration=iteration,
                model_used=model,
                duration_ms=round(duration_ms, 1),
            )

        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.warning("Guardian failed, defaulting to approved: %s", e)
            # On failure, approve — never block response delivery due to Guardian error
            return GuardianReport(
                approved=True,
                quality_score=0.5,
                iteration=iteration,
                model_used=model,
                duration_ms=round(duration_ms, 1),
                error=str(e),
            )

    @staticmethod
    def _parse_response(response: str) -> dict:
        """Parse the Guardian's structured response."""

        def extract(label: str) -> str:
            pattern = rf"{label}:\s*(.+?)(?=\n[A-Z_]+:|$)"
            match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
            return match.group(1).strip() if match else ""

        approved_str = extract("APPROVED")
        approved = approved_str.upper().strip() not in {"NO", "FALSE", "0"}

        issues_str = extract("ISSUES")
        issues: list[str] = []
        if issues_str and issues_str.lower() != "none":
            # Split by numbered list items or newlines
            raw_issues = re.split(r"\d+\.\s*|\n-\s*|\n\*\s*", issues_str)
            issues = [i.strip() for i in raw_issues if i.strip()]

        revision_notes = extract("REVISION_NOTES")
        if revision_notes.lower() == "none":
            revision_notes = ""

        quality_str = extract("QUALITY_SCORE")
        try:
            quality_score = float(re.search(r"\d+\.?\d*", quality_str).group())
            quality_score = min(1.0, max(0.0, quality_score))
        except Exception:
            quality_score = 0.7 if approved else 0.3

        return {
            "approved": approved,
            "issues": issues,
            "revision_notes": revision_notes,
            "quality_score": quality_score,
        }

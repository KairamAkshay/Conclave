"""
Conclave — Expert Agents

Each expert is a specialized LLM invocation with a role-specific system prompt
from the AI Constitution. Experts run sequentially to avoid VRAM contention
on constrained hardware (a future parallel mode can be added for powerful systems).
"""

import logging
import time
from typing import Optional

from app.services.council.constitution import (
    ExpertRole,
    get_expert_display_name,
    get_system_prompt,
)
from app.services.council.models import ExpertTurn
from app.services.router.client import ChatMessage, InferenceClient

logger = logging.getLogger(__name__)

# Default preferred models ordered by capability vs size trade-off
PREFERRED_MODELS = [
    "llama3.2:3b",
    "llama3.1:8b",
    "llama3:8b",
    "mistral:7b",
    "phi3:mini",
    "phi3:3.8b",
    "gemma2:2b",
    "tinyllama:1.1b",
]


class ExpertRegistry:
    """
    Maps ExpertRole values to execution logic.
    All experts share the same execution path — only the system prompt differs.
    This enforces the Constitution's role separation at the architecture level.
    """

    ROLE_MAP: dict[str, ExpertRole] = {
        role.value: role for role in ExpertRole
    }

    @classmethod
    def resolve(cls, role_name: str) -> Optional[ExpertRole]:
        """Resolve a role name string to an ExpertRole enum."""
        return cls.ROLE_MAP.get(role_name)


class ExpertRunner:
    """
    Executes a single expert turn against the Ollama model.
    """

    def __init__(self, client: InferenceClient) -> None:
        self.client = client

    async def run(
        self,
        role: ExpertRole,
        query: str,
        model: str,
        context: Optional[str] = None,
        temperature: float = 0.7,
    ) -> ExpertTurn:
        """
        Run one expert turn. Returns an ExpertTurn — never raises.
        Errors are captured in ExpertTurn.error.
        """
        start = time.perf_counter()
        display_name = get_expert_display_name(role)
        system_prompt = get_system_prompt(role)

        # Build message context
        messages: list[ChatMessage] = [
            ChatMessage(role="system", content=system_prompt),
        ]

        # Include prior context (e.g., subtask context) if available
        if context:
            messages.append(
                ChatMessage(
                    role="user",
                    content=f"Additional context:\n{context}\n\nTask: {query}",
                )
            )
        else:
            messages.append(ChatMessage(role="user", content=query))

        logger.info(
            "Running expert: %s | model=%s | query_len=%d",
            display_name, model, len(query),
        )

        try:
            response = await self.client.chat(
                model=model,
                messages=messages,
                temperature=temperature,
                task_type="expert",
            )
            duration_ms = (time.perf_counter() - start) * 1000

            return ExpertTurn(
                role=role,
                display_name=display_name,
                model_used=model,
                content=response.message.content,
                tokens_generated=response.eval_count,
                tokens_input=response.prompt_eval_count,
                duration_ms=round(duration_ms, 1),
            )

        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error("Expert %s failed: %s", display_name, e)
            return ExpertTurn(
                role=role,
                display_name=display_name,
                model_used=model,
                content="",
                duration_ms=round(duration_ms, 1),
                error=str(e),
            )


class DevilsAdvocateRunner:
    """
    Runs the Devil's Advocate agent against the collected expert responses.
    The DA receives all expert outputs and must challenge them.
    """

    def __init__(self, client: InferenceClient) -> None:
        self.client = client
        self.runner = ExpertRunner(client)

    async def run(
        self,
        original_query: str,
        expert_turns: list[ExpertTurn],
        model: str,
    ):
        """Run the Devil's Advocate against all expert responses."""
        from app.services.council.models import DevilsAdvocateTurn

        start = time.perf_counter()

        # Build the DA's prompt with all expert responses
        expert_summary = self._build_expert_summary(expert_turns)

        prompt = (
            f"Original query:\n{original_query}\n\n"
            f"Expert responses to challenge:\n\n{expert_summary}\n\n"
            "Challenge these responses. Find the weaknesses."
        )

        system = get_system_prompt(ExpertRole.DEVILS_ADVOCATE)

        try:
            response = await self.client.generate(
                model=model,
                prompt=prompt,
                system=system,
                temperature=0.8,  # Slightly higher for more critical thinking
                task_type="devils_advocate",
            )

            duration_ms = (time.perf_counter() - start) * 1000
            verdict = self._extract_verdict(response)

            return DevilsAdvocateTurn(
                model_used=model,
                content=response,
                verdict=verdict,
                duration_ms=round(duration_ms, 1),
            )

        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error("Devil's Advocate failed: %s", e)
            from app.services.council.models import DevilsAdvocateTurn
            return DevilsAdvocateTurn(
                model_used=model,
                content="Unable to critique responses at this time.",
                verdict="UNKNOWN",
                duration_ms=round(duration_ms, 1),
                error=str(e),
            )

    @staticmethod
    def _build_expert_summary(turns: list[ExpertTurn]) -> str:
        parts = []
        for t in turns:
            if not t.error:
                parts.append(f"[{t.display_name}]:\n{t.content}")
        return "\n\n---\n\n".join(parts) if parts else "No expert responses available."

    @staticmethod
    def _extract_verdict(content: str) -> str:
        """Extract the verdict keyword from the DA's response."""
        verdicts = ["MAJOR_FLAWS", "MINOR_FLAWS", "EDGE_CASES_ONLY", "SOUND_WITH_CAVEATS"]
        upper = content.upper()
        for v in verdicts:
            if v in upper:
                return v
        return "MINOR_FLAWS"  # Default assumption


class JudgeRunner:
    """
    Runs the Judge agent — evaluates experts + DA critique, never generates new content.
    """

    def __init__(self, client: InferenceClient) -> None:
        self.client = client

    async def run(
        self,
        original_query: str,
        expert_turns: list[ExpertTurn],
        da_critique: str,
        model: str,
    ):
        from app.services.council.models import JudgeTurn
        import re

        start = time.perf_counter()

        expert_summary = "\n\n---\n\n".join(
            f"[{t.display_name}]:\n{t.content}"
            for t in expert_turns
            if not t.error and t.content
        )

        prompt = (
            f"Original query:\n{original_query}\n\n"
            f"Expert responses:\n\n{expert_summary}\n\n"
            f"Devil's Advocate critique:\n{da_critique}\n\n"
            "Evaluate these responses and produce your judgment."
        )

        system = get_system_prompt(ExpertRole.JUDGE)

        try:
            response = await self.client.generate(
                model=model,
                prompt=prompt,
                system=system,
                temperature=0.3,  # Low temp — Judge should be consistent
                task_type="judge",
            )

            duration_ms = (time.perf_counter() - start) * 1000
            parsed = self._parse_judge_response(response)

            return JudgeTurn(
                model_used=model,
                raw_output=response,
                duration_ms=round(duration_ms, 1),
                **parsed,
            )

        except Exception as e:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.error("Judge failed: %s", e)

            # Fallback: use best expert response directly
            best_expert = max(
                (t for t in expert_turns if not t.error),
                key=lambda t: len(t.content),
                default=None,
            )
            return JudgeTurn(
                model_used=model,
                raw_output="",
                synthesis=best_expert.content if best_expert else "Unable to produce a response.",
                confidence=0.3,
                reasoning="Judge failed; falling back to longest expert response.",
                consensus=False,
                addressed_critiques="Unable to address critiques due to judge failure.",
                duration_ms=round(duration_ms, 1),
                error=str(e),
            )

    @staticmethod
    def _parse_judge_response(response: str) -> dict:
        """Parse structured sections from the Judge's output."""
        import re

        def extract(label: str) -> str:
            pattern = rf"{label}:\s*(.+?)(?=\n[A-Z_]+:|$)"
            match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
            return match.group(1).strip() if match else ""

        synthesis = extract("SYNTHESIS") or response
        confidence_str = extract("CONFIDENCE")
        reasoning = extract("REASONING")
        consensus_str = extract("CONSENSUS")
        addressed = extract("ADDRESSED_CRITIQUES")

        # Parse confidence
        try:
            confidence = float(re.search(r"\d+\.?\d*", confidence_str).group())
            confidence = min(1.0, max(0.0, confidence))
        except Exception:
            confidence = 0.5

        consensus = consensus_str.upper().strip() in {"YES", "TRUE", "1"}

        return {
            "synthesis": synthesis,
            "confidence": confidence,
            "reasoning": reasoning or "No explicit reasoning provided.",
            "consensus": consensus,
            "addressed_critiques": addressed or "No explicit critique response.",
        }

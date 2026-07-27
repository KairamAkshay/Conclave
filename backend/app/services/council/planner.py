"""
Conclave — Task Planner Agent

The Planner analyzes the user query and produces a structured TaskPlan
that tells the engine which experts to activate and why.

Two modes:
  1. LLM Mode — uses Ollama to intelligently plan (when available)
  2. Rule-based Fallback — keyword heuristics when Ollama is unavailable
"""

import json
import logging
import re
import time
from typing import Optional

from app.services.council.constitution import ExpertRole, get_system_prompt
from app.services.council.models import TaskPlan
from app.services.router.client import InferenceClient

logger = logging.getLogger(__name__)


# ── Rule-based Fallback ───────────────────────────────────────────────────────

_CODING_KEYWORDS = {
    "code", "function", "class", "implement", "bug", "debug", "error",
    "python", "javascript", "typescript", "rust", "go", "java", "c++",
    "api", "algorithm", "script", "program", "refactor", "optimize",
    "test", "unit test", "sql", "query", "database", "schema",
}

_SECURITY_KEYWORDS = {
    "security", "vulnerability", "exploit", "injection", "xss", "csrf",
    "authentication", "authorization", "password", "token", "jwt",
    "encrypt", "decrypt", "hash", "salt", "owasp", "cve", "penetration",
    "attack", "malware", "phishing", "threat", "audit",
}

_RESEARCH_KEYWORDS = {
    "research", "explain", "what is", "how does", "why", "compare",
    "difference", "history", "overview", "summarize", "analyze",
    "pros and cons", "advantages", "disadvantages", "best practice",
}

_VISION_KEYWORDS = {
    "image", "picture", "photo", "screenshot", "diagram", "chart",
    "visual", "see", "look at", "describe", "analyze image",
}


def _rule_based_plan(query: str) -> TaskPlan:
    """
    Produce a plan using keyword heuristics.
    Used as fallback when Ollama is not available.
    """
    query_lower = query.lower()
    words = set(query_lower.split())

    selected: list[str] = []
    task_type = "general"

    # Detect domain
    is_coding = bool(words & _CODING_KEYWORDS or any(k in query_lower for k in _CODING_KEYWORDS))
    is_security = bool(words & _SECURITY_KEYWORDS or any(k in query_lower for k in _SECURITY_KEYWORDS))
    is_research = bool(words & _RESEARCH_KEYWORDS or any(k in query_lower for k in _RESEARCH_KEYWORDS))
    is_vision = bool(words & _VISION_KEYWORDS or any(k in query_lower for k in _VISION_KEYWORDS))

    if is_coding:
        selected.append(ExpertRole.CODING.value)
        task_type = "coding"
    if is_security:
        selected.append(ExpertRole.SECURITY.value)
        if task_type == "general":
            task_type = "security"
    if is_research and not is_coding:
        selected.append(ExpertRole.RESEARCHER.value)
        if task_type == "general":
            task_type = "research"
    if is_vision:
        selected.append(ExpertRole.VISION.value)
        task_type = "vision"

    # Always have at least one expert
    if not selected:
        selected = [ExpertRole.GENERAL.value]

    if len(selected) > 1:
        task_type = "mixed"

    # Complexity heuristic: word count
    word_count = len(query.split())
    if word_count < 15:
        complexity = "simple"
    elif word_count < 50:
        complexity = "moderate"
    else:
        complexity = "complex"

    return TaskPlan(
        task_type=task_type,
        complexity=complexity,
        selected_experts=selected[:3],  # Max 3
        reasoning=f"Rule-based selection: detected {task_type} task from query keywords.",
        subtasks=[query],
        fallback_used=True,
    )


# ── Planner Agent ─────────────────────────────────────────────────────────────

class PlannerAgent:
    """
    Analyzes user queries and produces structured TaskPlans.
    Uses LLM planning when Ollama is available, falls back to rule-based heuristics.
    """

    def __init__(self, client: InferenceClient) -> None:
        self.client = client

    async def plan(
        self,
        query: str,
        model: Optional[str] = None,
    ) -> TaskPlan:
        """
        Produce a TaskPlan for the given query.
        Tries LLM planning first, falls back to rule-based.
        """
        start = time.perf_counter()

        if model:
            try:
                plan = await self._llm_plan(query, model)
                plan.duration_ms = (time.perf_counter() - start) * 1000
                plan.model_used = model
                logger.info(
                    "LLM plan: type=%s complexity=%s experts=%s",
                    plan.task_type, plan.complexity, plan.selected_experts,
                )
                return plan
            except Exception as e:
                logger.warning("LLM planning failed, falling back: %s", e)

        # Fallback
        plan = _rule_based_plan(query)
        plan.duration_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "Rule-based plan: type=%s experts=%s",
            plan.task_type, plan.selected_experts,
        )
        return plan

    async def _llm_plan(self, query: str, model: str) -> TaskPlan:
        """Use an LLM to produce a structured plan."""
        system = get_system_prompt(ExpertRole.PLANNER)
        response = await self.client.generate(
            model=model,
            prompt=f"Analyze this task and create a plan:\n\n{query}",
            system=system,
            temperature=0.2,  # Low temperature for structured output
            task_type="planner",
        )

        return self._parse_plan_response(response)

    @staticmethod
    def _parse_plan_response(response: str) -> TaskPlan:
        """Parse the LLM's JSON plan response. Raises on failure."""
        # Strip markdown code blocks if present
        cleaned = re.sub(r"```(?:json)?\s*|\s*```", "", response).strip()

        # Extract JSON object
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError(f"No JSON found in plan response: {response[:200]}")

        data = json.loads(match.group())

        # Validate expert names
        valid_experts = {role.value for role in ExpertRole}
        raw_experts = data.get("selected_experts", [ExpertRole.GENERAL.value])
        experts = [e for e in raw_experts if e in valid_experts]
        if not experts:
            experts = [ExpertRole.GENERAL.value]

        return TaskPlan(
            task_type=data.get("task_type", "general"),
            complexity=data.get("complexity", "moderate"),
            selected_experts=experts[:3],
            reasoning=data.get("reasoning", ""),
            subtasks=data.get("subtasks", []),
        )

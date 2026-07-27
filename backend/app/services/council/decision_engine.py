"""
Conclave — Decision Engine

Runs BEFORE routing to determine the intelligence budget for a request.
Analyzes complexity, task type, domain, risk, required tools, and required experts
to produce an IntelligenceBudget that controls how much compute is allocated.

The Decision Engine implements the Principle of Necessary Intelligence:
  - Dynamically allocate exactly the amount of intelligence required
  - Never sacrifice answer quality
  - Never waste unnecessary computation
  - Quality is always prioritized; efficiency is optimized afterwards
"""

import logging
import re
import time
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ── Intelligence Budget Levels ────────────────────────────────────────────────

class IntelligenceLevel(str, Enum):
    LOW = "LOW"           # Simple conversational, greeting, translation
    MEDIUM = "MEDIUM"     # Standard questions, single-expert tasks
    HIGH = "HIGH"         # Complex multi-expert tasks
    CRITICAL = "CRITICAL" # High-risk, requires full validation


class RiskLevel(str, Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ── Decision Result ──────────────────────────────────────────────────────────

class DecisionResult(BaseModel):
    """Output of the Decision Engine."""
    intelligence_level: IntelligenceLevel
    task_type: str = "general"
    domain: str = "general"
    complexity: str = "simple"  # simple | moderate | complex
    risk: RiskLevel = RiskLevel.NONE
    required_experts: list[str] = Field(default_factory=list)
    skip_council: bool = False  # True = single model, no council
    reasoning: str = ""
    duration_ms: float = 0.0


# ── Detection Patterns ────────────────────────────────────────────────────────

_GREETING_PATTERNS = [
    r"^(hi|hello|hey|good\s*(morning|afternoon|evening|night)|howdy|sup|yo|greetings)\s*[!.,?]*$",
    r"^how\s+are\s+you",
    r"^what'?s\s+up",
    r"^thanks?\s*[!.]*$",
    r"^thank\s+you\s*[!.]*$",
    r"^bye|^goodbye|^see\s+you|^later",
]

_TRANSLATION_PATTERNS = [
    r"translate\s+.+\s+to\s+\w+",
    r"how\s+do\s+you\s+say\s+.+\s+in\s+\w+",
    r"what\s+is\s+.+\s+in\s+(spanish|french|german|chinese|japanese|korean|arabic|hindi|portuguese|russian|italian)",
]

_CODING_KEYWORDS = {
    "code", "function", "class", "implement", "bug", "debug", "error",
    "python", "javascript", "typescript", "rust", "go", "java", "c++",
    "api", "algorithm", "script", "program", "refactor", "optimize",
    "test", "unit test", "sql", "query", "database", "schema",
    "compile", "build", "deploy", "docker", "kubernetes", "git",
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

_MEDICAL_KEYWORDS = {
    "medical", "health", "symptom", "diagnosis", "treatment", "drug",
    "medication", "disease", "condition", "patient", "clinical",
    "surgery", "doctor", "hospital", "therapy", "prescription",
}

_MATH_KEYWORDS = {
    "calculate", "equation", "formula", "integral", "derivative",
    "proof", "theorem", "algebra", "calculus", "statistics",
    "probability", "matrix", "vector", "linear", "polynomial",
}


# ── Decision Engine ──────────────────────────────────────────────────────────

class DecisionEngine:
    """
    Analyzes incoming queries and produces an IntelligenceBudget
    before any model is invoked. Uses rule-based heuristics to avoid
    spending tokens on classification.
    """

    def analyze(self, query: str) -> DecisionResult:
        """
        Analyze a query and produce a DecisionResult.
        This is entirely rule-based — no LLM call needed.
        """
        start = time.perf_counter()
        query_lower = query.lower().strip()
        words = set(query_lower.split())
        word_count = len(query.split())

        # ── Step 1: Detect trivial patterns ────────────────────────────────
        if self._is_greeting(query_lower):
            duration = (time.perf_counter() - start) * 1000
            return DecisionResult(
                intelligence_level=IntelligenceLevel.LOW,
                task_type="conversational",
                domain="social",
                complexity="simple",
                risk=RiskLevel.NONE,
                skip_council=True,
                reasoning="Detected greeting/conversational pattern. Single model sufficient.",
                duration_ms=round(duration, 1),
            )

        if self._is_translation(query_lower):
            duration = (time.perf_counter() - start) * 1000
            return DecisionResult(
                intelligence_level=IntelligenceLevel.LOW,
                task_type="translation",
                domain="language",
                complexity="simple",
                risk=RiskLevel.NONE,
                skip_council=True,
                reasoning="Detected translation request. Single model sufficient.",
                duration_ms=round(duration, 1),
            )

        # ── Step 2: Detect domain and task type ────────────────────────────
        task_type, domain, experts = self._classify_domain(query_lower, words)

        # ── Step 3: Assess complexity ──────────────────────────────────────
        complexity = self._assess_complexity(query_lower, words, word_count, experts)

        # ── Step 4: Assess risk ────────────────────────────────────────────
        risk = self._assess_risk(domain, task_type, query_lower)

        # ── Step 5: Determine intelligence level ───────────────────────────
        intelligence_level = self._determine_level(complexity, risk, len(experts))
        skip_council = intelligence_level == IntelligenceLevel.LOW

        reasoning = self._build_reasoning(
            task_type, domain, complexity, risk, experts, intelligence_level
        )

        duration = (time.perf_counter() - start) * 1000
        logger.info(
            "Decision Engine: level=%s type=%s domain=%s complexity=%s risk=%s experts=%s (%.1fms)",
            intelligence_level.value, task_type, domain, complexity, risk.value,
            experts, duration,
        )

        return DecisionResult(
            intelligence_level=intelligence_level,
            task_type=task_type,
            domain=domain,
            complexity=complexity,
            risk=risk,
            required_experts=experts,
            skip_council=skip_council,
            reasoning=reasoning,
            duration_ms=round(duration, 1),
        )

    # ── Pattern Detection ─────────────────────────────────────────────────────

    def _is_greeting(self, query: str) -> bool:
        return any(re.match(p, query, re.IGNORECASE) for p in _GREETING_PATTERNS)

    def _is_translation(self, query: str) -> bool:
        return any(re.search(p, query, re.IGNORECASE) for p in _TRANSLATION_PATTERNS)

    # ── Domain Classification ─────────────────────────────────────────────────

    def _classify_domain(
        self, query: str, words: set[str]
    ) -> tuple[str, str, list[str]]:
        """Classify domain and select required experts."""
        experts: list[str] = []
        task_type = "general"
        domain = "general"

        is_coding = bool(words & _CODING_KEYWORDS or any(k in query for k in _CODING_KEYWORDS if " " not in k))
        is_security = bool(words & _SECURITY_KEYWORDS or any(k in query for k in _SECURITY_KEYWORDS if " " not in k))
        is_research = bool(words & _RESEARCH_KEYWORDS or any(k in query for k in _RESEARCH_KEYWORDS))
        is_medical = bool(words & _MEDICAL_KEYWORDS or any(k in query for k in _MEDICAL_KEYWORDS if " " not in k))
        is_math = bool(words & _MATH_KEYWORDS or any(k in query for k in _MATH_KEYWORDS if " " not in k))

        if is_coding:
            experts.append("coding_expert")
            task_type = "coding"
            domain = "software"
        if is_security:
            experts.append("security_expert")
            if task_type == "general":
                task_type = "security"
                domain = "security"
        if is_research:
            experts.append("researcher")
            if task_type == "general":
                task_type = "research"
                domain = "knowledge"
        if is_medical:
            experts.append("researcher")
            task_type = "research"
            domain = "medical"
        if is_math:
            experts.append("coding_expert")
            if task_type == "general":
                task_type = "mathematics"
                domain = "mathematics"

        if not experts:
            experts = ["general_expert"]

        if len(experts) > 1:
            task_type = "mixed"

        return task_type, domain, experts[:3]

    # ── Complexity Assessment ─────────────────────────────────────────────────

    def _assess_complexity(
        self, query: str, words: set[str], word_count: int, experts: list[str]
    ) -> str:
        """Assess complexity: simple | moderate | complex."""
        complexity_score = 0

        # Word count contributes to complexity
        if word_count >= 80:
            complexity_score += 3
        elif word_count >= 40:
            complexity_score += 2
        elif word_count >= 15:
            complexity_score += 1

        # Multiple experts = more complex
        if len(experts) >= 3:
            complexity_score += 2
        elif len(experts) >= 2:
            complexity_score += 1

        # Complexity indicators in the query
        complexity_indicators = {
            "architecture", "design", "system", "distributed", "microservice",
            "scalability", "optimize", "benchmark", "compare", "evaluate",
            "tradeoff", "trade-off", "production", "enterprise",
        }
        if words & complexity_indicators:
            complexity_score += 1

        if complexity_score >= 4:
            return "complex"
        elif complexity_score >= 2:
            return "moderate"
        return "simple"

    # ── Risk Assessment ───────────────────────────────────────────────────────

    def _assess_risk(self, domain: str, task_type: str, query: str) -> RiskLevel:
        """Assess risk level based on domain and content."""
        if domain == "medical":
            return RiskLevel.HIGH
        if domain == "security":
            return RiskLevel.MEDIUM
        if "production" in query or "deploy" in query:
            return RiskLevel.MEDIUM
        if task_type == "coding":
            return RiskLevel.LOW
        return RiskLevel.NONE

    # ── Intelligence Level Determination ──────────────────────────────────────

    def _determine_level(
        self, complexity: str, risk: RiskLevel, expert_count: int
    ) -> IntelligenceLevel:
        """Map complexity + risk to an intelligence level."""
        if risk in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            return IntelligenceLevel.CRITICAL

        if complexity == "complex":
            return IntelligenceLevel.HIGH

        if complexity == "moderate" or expert_count >= 2:
            return IntelligenceLevel.MEDIUM

        return IntelligenceLevel.LOW

    # ── Reasoning ─────────────────────────────────────────────────────────────

    def _build_reasoning(
        self, task_type: str, domain: str, complexity: str,
        risk: RiskLevel, experts: list[str], level: IntelligenceLevel,
    ) -> str:
        parts = [
            f"Task type: {task_type}",
            f"Domain: {domain}",
            f"Complexity: {complexity}",
            f"Risk: {risk.value}",
            f"Experts needed: {', '.join(experts)}",
        ]
        if level == IntelligenceLevel.LOW:
            parts.append("Routing to single model — minimal intelligence required.")
        elif level == IntelligenceLevel.MEDIUM:
            parts.append("Routing to selected experts — moderate intelligence budget.")
        elif level == IntelligenceLevel.HIGH:
            parts.append("Full council pipeline — high intelligence budget allocated.")
        elif level == IntelligenceLevel.CRITICAL:
            parts.append("Critical task — full council with enhanced validation.")
        return " | ".join(parts)


# ── Singleton ─────────────────────────────────────────────────────────────────
decision_engine = DecisionEngine()

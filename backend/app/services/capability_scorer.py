"""
Conclave — AI Capability Scorer

Converts raw hardware scan data into an AI Capability Score (0–100)
and assigns a human-readable tier with model size recommendations.

Scoring logic:
  - RAM contributes up to 25 points
  - CPU contributes up to 20 points
  - GPU presence contributes up to 10 points
  - GPU VRAM contributes up to 35 points (most impactful for LLM inference)
  - Ollama availability contributes up to 10 points

Tiers:
  minimal  (0–20)  — CPU-only, very small models
  basic    (21–40) — CPU-only, small models feasible
  capable  (41–60) — GPU present, 7B models run well
  powerful (61–80) — Strong GPU, 13–34B models
  extreme  (81–100)— High VRAM, 70B+ models possible
"""

import logging
from dataclasses import dataclass
from typing import Optional

from app.services.hardware_scanner import HardwareScanData

logger = logging.getLogger(__name__)


# ── Result Container ──────────────────────────────────────────────────────────

@dataclass
class CapabilityScore:
    score: float                          # 0.0 – 100.0
    tier: str                             # minimal | basic | capable | powerful | extreme
    tier_label: str                       # Human-readable label
    description: str                      # Plain-English summary
    recommended_model_size: str           # e.g. "3B", "7B", "13B", "34B", "70B+"
    recommended_models: list[str]         # Suggested Ollama model tags
    max_model_size_gb: float              # Estimated max model size in GB
    can_run_vision: bool
    can_run_function_calling: bool
    can_run_coding: bool
    score_breakdown: dict[str, float]     # Scores per category for UI display
    upgrade_suggestions: list[str]        # What would improve performance most


# ── Tier Definitions ──────────────────────────────────────────────────────────

_TIERS = [
    (81, "extreme",  "Extreme AI Powerhouse"),
    (61, "powerful", "Powerful AI Workstation"),
    (41, "capable",  "AI-Capable System"),
    (21, "basic",    "Basic AI System"),
    (0,  "minimal",  "Minimal AI System"),
]

_TIER_RECOMMENDATIONS: dict[str, dict] = {
    "minimal": {
        "model_size": "1B–3B",
        "max_gb": 4.0,
        "models": ["tinyllama:1.1b", "phi3:mini", "qwen2:0.5b"],
        "vision": False,
        "function_calling": False,
        "coding": False,
        "description": (
            "Your system can run very small models with limited speed. "
            "Consider upgrading RAM or adding a GPU for a better experience."
        ),
    },
    "basic": {
        "model_size": "3B–7B",
        "max_gb": 8.0,
        "models": ["llama3.2:3b", "phi3:mini", "mistral:7b-instruct-q4_0"],
        "vision": False,
        "function_calling": True,
        "coding": True,
        "description": (
            "Your system can run small to medium models at a reasonable speed. "
            "7B models are feasible with 4-bit quantization."
        ),
    },
    "capable": {
        "model_size": "7B–13B",
        "max_gb": 16.0,
        "models": ["llama3.1:8b", "mistral:7b", "codellama:13b", "llava:7b"],
        "vision": True,
        "function_calling": True,
        "coding": True,
        "description": (
            "Your system handles popular 7B–13B models well. "
            "Vision and code models are fully supported."
        ),
    },
    "powerful": {
        "model_size": "13B–34B",
        "max_gb": 40.0,
        "models": ["llama3.1:70b-instruct-q4_0", "codellama:34b", "mixtral:8x7b", "llava:13b"],
        "vision": True,
        "function_calling": True,
        "coding": True,
        "description": (
            "Your system is a strong AI workstation. Large 34B models and "
            "Mixture-of-Experts architectures run comfortably."
        ),
    },
    "extreme": {
        "model_size": "70B+",
        "max_gb": 100.0,
        "models": ["llama3.1:70b", "mixtral:8x22b", "codestral:22b", "llava:34b"],
        "vision": True,
        "function_calling": True,
        "coding": True,
        "description": (
            "Elite hardware. You can run the largest available open-weight models "
            "at full precision with excellent speed."
        ),
    },
}


# ── Scorer ────────────────────────────────────────────────────────────────────

class CapabilityScorer:
    """
    Computes an AI Capability Score from hardware scan data.
    Scoring is intentionally transparent and documented so users
    understand why they received their score.
    """

    def compute(self, scan: HardwareScanData) -> CapabilityScore:
        breakdown: dict[str, float] = {}

        # ── RAM score (0–25 pts) ───────────────────────────────────────────
        ram_score = self._score_ram(scan.memory.total_gb)
        breakdown["RAM"] = round(ram_score, 1)

        # ── CPU score (0–20 pts) ───────────────────────────────────────────
        cpu_score = self._score_cpu(
            scan.cpu.cores_physical, scan.cpu.frequency_mhz
        )
        breakdown["CPU"] = round(cpu_score, 1)

        # ── GPU presence (0–10 pts) ────────────────────────────────────────
        gpu_presence = 10.0 if scan.gpu.available else 0.0
        breakdown["GPU Presence"] = gpu_presence

        # ── GPU VRAM score (0–35 pts) ──────────────────────────────────────
        vram_score = self._score_vram(
            scan.gpu.vram_total_gb if scan.gpu.available else None,
            scan.gpu.cuda_available,
        )
        breakdown["GPU VRAM"] = round(vram_score, 1)

        # ── Ollama (0–10 pts) ──────────────────────────────────────────────
        ollama_score = self._score_ollama(scan.ollama.installed, scan.ollama.running)
        breakdown["Ollama"] = ollama_score

        total = sum(breakdown.values())
        total = min(100.0, round(total, 1))

        tier, tier_label = self._get_tier(total)
        rec = _TIER_RECOMMENDATIONS[tier]

        # Upgrade suggestions based on weakest areas
        suggestions = self._upgrade_suggestions(scan, breakdown)

        logger.info(
            "Capability score computed: %.1f (%s) | breakdown: %s",
            total, tier, breakdown,
        )

        return CapabilityScore(
            score=total,
            tier=tier,
            tier_label=tier_label,
            description=rec["description"],
            recommended_model_size=rec["model_size"],
            recommended_models=rec["models"],
            max_model_size_gb=rec["max_gb"],
            can_run_vision=rec["vision"],
            can_run_function_calling=rec["function_calling"],
            can_run_coding=rec["coding"],
            score_breakdown=breakdown,
            upgrade_suggestions=suggestions,
        )

    # ── Subscorers ────────────────────────────────────────────────────────────

    @staticmethod
    def _score_ram(total_gb: Optional[float]) -> float:
        """RAM contributes 0–25 points."""
        if total_gb is None:
            return 0.0
        if total_gb >= 64:  return 25.0
        if total_gb >= 32:  return 20.0
        if total_gb >= 16:  return 15.0
        if total_gb >= 12:  return 10.0
        if total_gb >= 8:   return 7.0
        if total_gb >= 4:   return 3.0
        return 1.0

    @staticmethod
    def _score_cpu(cores: Optional[int], freq_mhz: Optional[float]) -> float:
        """CPU contributes 0–20 points based on cores + frequency."""
        if cores is None:
            return 5.0  # Assume basic CPU

        core_score = 0.0
        if cores >= 16:  core_score = 12.0
        elif cores >= 8: core_score = 9.0
        elif cores >= 6: core_score = 7.0
        elif cores >= 4: core_score = 5.0
        elif cores >= 2: core_score = 3.0
        else:            core_score = 1.0

        freq_score = 0.0
        if freq_mhz:
            if freq_mhz >= 4500:  freq_score = 8.0
            elif freq_mhz >= 3500: freq_score = 6.0
            elif freq_mhz >= 2500: freq_score = 4.0
            else:                  freq_score = 2.0

        return min(20.0, core_score + freq_score)

    @staticmethod
    def _score_vram(vram_gb: Optional[float], cuda: bool) -> float:
        """
        VRAM is the single most important factor for LLM inference.
        Contributes 0–35 points.
        """
        if vram_gb is None:
            return 0.0

        # CUDA GPU
        if cuda:
            if vram_gb >= 48:  return 35.0
            if vram_gb >= 24:  return 30.0
            if vram_gb >= 16:  return 25.0
            if vram_gb >= 12:  return 20.0
            if vram_gb >= 8:   return 15.0
            if vram_gb >= 6:   return 10.0
            if vram_gb >= 4:   return 6.0
            return 3.0

        # Non-CUDA GPU (Apple Silicon, AMD) — partial credit
        if vram_gb >= 32:  return 28.0
        if vram_gb >= 16:  return 22.0
        if vram_gb >= 8:   return 14.0
        return 5.0

    @staticmethod
    def _score_ollama(installed: bool, running: bool) -> float:
        """Ollama contributes 0–10 points."""
        if running:    return 10.0
        if installed:  return 5.0
        return 0.0

    @staticmethod
    def _get_tier(score: float) -> tuple[str, str]:
        for threshold, tier, label in _TIERS:
            if score >= threshold:
                return tier, label
        return "minimal", "Minimal AI System"

    @staticmethod
    def _upgrade_suggestions(
        scan: HardwareScanData, breakdown: dict[str, float]
    ) -> list[str]:
        suggestions = []
        ram_gb = scan.memory.total_gb or 0

        if not scan.gpu.available:
            suggestions.append(
                "Add a dedicated NVIDIA GPU — this is the single biggest upgrade "
                "for AI inference performance."
            )
        elif scan.gpu.vram_total_gb and scan.gpu.vram_total_gb < 8:
            suggestions.append(
                f"Your GPU has {scan.gpu.vram_total_gb:.0f}GB VRAM. "
                "Upgrading to a GPU with 8GB+ VRAM (e.g., RTX 3060/4060) would "
                "unlock 7B–13B models."
            )
        elif scan.gpu.vram_total_gb and scan.gpu.vram_total_gb < 16:
            suggestions.append(
                "A GPU with 16GB+ VRAM (e.g., RTX 4080, A4000) would let you "
                "run 13B–34B models comfortably."
            )

        if ram_gb < 16:
            suggestions.append(
                f"You have {ram_gb:.0f}GB RAM. Upgrading to 16GB+ helps with "
                "model loading and multi-expert council performance."
            )
        elif ram_gb < 32:
            suggestions.append(
                "32GB+ RAM allows running larger models via RAM offloading "
                "when VRAM is exhausted."
            )

        if not scan.ollama.installed:
            suggestions.append(
                "Install Ollama to enable local AI model execution. "
                "Conclave will configure it automatically."
            )
        elif not scan.ollama.running:
            suggestions.append("Start the Ollama service to enable model inference.")

        return suggestions

# ── Singleton ─────────────────────────────────────────────────────────────────
capability_scorer = CapabilityScorer()

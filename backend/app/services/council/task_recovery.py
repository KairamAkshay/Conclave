"""
Conclave — Task Recovery Engine

Handles failures at any stage of the council pipeline.
Automatically retries or selects fallback models before showing errors.

Handles:
  - Timeout
  - Missing model
  - Ollama disconnected
  - GPU OOM
  - Runtime exceptions

Strategy: auto-retry → fallback model → simpler pipeline → error only after all attempts fail.
"""

import logging
import asyncio
from typing import Callable, Any, Optional

logger = logging.getLogger(__name__)

# Fallback model chain: try progressively smaller models
FALLBACK_CHAIN = [
    "llama3.2:3b",
    "phi3:mini",
    "tinyllama:1.1b",
]


class TaskRecoveryEngine:
    """
    Wraps pipeline stage executions with automatic retry and fallback logic.
    """

    def __init__(self, max_retries: int = 2, retry_delay: float = 1.0) -> None:
        self.max_retries = max_retries
        self.retry_delay = retry_delay

    async def execute_with_recovery(
        self,
        stage_name: str,
        execute_fn: Callable,
        *args,
        fallback_fn: Optional[Callable] = None,
        **kwargs,
    ) -> Any:
        """
        Execute a function with automatic retry and fallback.
        
        Args:
            stage_name: Human-readable stage name for logging
            execute_fn: The async function to execute
            fallback_fn: Optional fallback function if all retries fail
        
        Returns:
            The result of execute_fn or fallback_fn
        
        Raises:
            The last exception if all recovery attempts fail and no fallback exists
        """
        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                result = await execute_fn(*args, **kwargs)
                if attempt > 1:
                    logger.info(
                        "Stage '%s' succeeded on attempt %d",
                        stage_name, attempt,
                    )
                return result

            except Exception as e:
                last_error = e
                error_type = self._classify_error(e)
                logger.warning(
                    "Stage '%s' failed (attempt %d/%d, type=%s): %s",
                    stage_name, attempt, self.max_retries, error_type, e,
                )

                if attempt < self.max_retries:
                    # Wait before retry with exponential backoff
                    delay = self.retry_delay * (2 ** (attempt - 1))
                    await asyncio.sleep(delay)

        # All retries exhausted — try fallback
        if fallback_fn:
            try:
                logger.info("Stage '%s': using fallback function", stage_name)
                return await fallback_fn(*args, **kwargs)
            except Exception as e:
                logger.error("Stage '%s' fallback also failed: %s", stage_name, e)

        # Everything failed
        logger.error(
            "Stage '%s': all recovery attempts exhausted. Last error: %s",
            stage_name, last_error,
        )
        raise last_error

    @staticmethod
    def _classify_error(error: Exception) -> str:
        """Classify an error for logging and recovery decisions."""
        error_str = str(error).lower()

        if "timeout" in error_str:
            return "timeout"
        if "out of memory" in error_str or "oom" in error_str or "cuda" in error_str:
            return "gpu_oom"
        if "connection" in error_str or "refused" in error_str:
            return "connection"
        if "not found" in error_str or "404" in error_str:
            return "model_missing"
        return "runtime"

    async def get_fallback_model(self) -> Optional[str]:
        """Try to find a fallback model from the chain."""
        try:
            from app.services.ollama_client import ollama_client
            for model in FALLBACK_CHAIN:
                if await ollama_client.is_model_available(model):
                    return model
        except Exception:
            pass
        return None


# ── Singleton ─────────────────────────────────────────────────────────────────
task_recovery = TaskRecoveryEngine()

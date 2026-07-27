"""
Conclave — Ollama Guardian Service

Startup verification service that checks the health of all critical
components on every application startup:
  - Ollama availability
  - Backend connectivity
  - Database state
  - Installed models

Auto-reconnects or restarts services when possible.
"""

import logging
import platform
import subprocess
import asyncio
from typing import Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class EnvironmentStatus(BaseModel):
    """Result of a full environment check."""
    ollama_installed: bool = False
    ollama_running: bool = False
    ollama_version: Optional[str] = None
    backend_running: bool = True  # We are the backend, so always True when checking
    database_available: bool = False
    models_installed: int = 0
    models_list: list[str] = Field(default_factory=list)
    hardware_detected: bool = False
    gpu_available: bool = False
    errors: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    all_healthy: bool = False


class OllamaGuardian:
    """
    Verifies system environment health on startup and on-demand.
    Provides auto-recovery capabilities.
    """

    async def verify_environment(self) -> EnvironmentStatus:
        """Run a comprehensive environment health check."""
        status = EnvironmentStatus()

        # Check database
        await self._check_database(status)

        # Check Ollama
        await self._check_ollama(status)

        # Check hardware
        self._check_hardware(status)

        # Determine overall health
        status.all_healthy = (
            status.ollama_running
            and status.database_available
            and status.models_installed > 0
        )

        # Generate recommendations
        self._generate_recommendations(status)

        logger.info(
            "Environment check: healthy=%s ollama=%s db=%s models=%d",
            status.all_healthy, status.ollama_running,
            status.database_available, status.models_installed,
        )

        return status

    async def _check_database(self, status: EnvironmentStatus) -> None:
        """Check database connectivity."""
        try:
            from app.core.database import get_db, engine
            from sqlalchemy import text
            from sqlalchemy.ext.asyncio import AsyncSession

            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
                status.database_available = True
        except Exception as e:
            status.database_available = False
            status.errors.append(f"Database: {e}")

    async def _check_ollama(self, status: EnvironmentStatus) -> None:
        """Check Ollama installation and service status."""
        # Check binary
        try:
            result = subprocess.run(
                ["ollama", "--version"],
                capture_output=True, text=True, timeout=5,
            )
            if result.returncode == 0:
                status.ollama_installed = True
                parts = (result.stdout.strip() or result.stderr.strip()).split()
                if parts:
                    status.ollama_version = parts[-1]
        except FileNotFoundError:
            status.ollama_installed = False
        except Exception as e:
            status.errors.append(f"Ollama version check: {e}")

        # Check HTTP API
        try:
            from app.services.ollama_client import ollama_client
            svc_status = await ollama_client.get_status()
            status.ollama_running = svc_status.available
            if svc_status.available:
                status.models_installed = len(svc_status.models)
                status.models_list = [m.name for m in svc_status.models]
        except Exception as e:
            status.ollama_running = False
            status.errors.append(f"Ollama API: {e}")

    def _check_hardware(self, status: EnvironmentStatus) -> None:
        """Quick hardware availability check."""
        try:
            import psutil
            status.hardware_detected = True
        except ImportError:
            status.hardware_detected = False

        # Quick GPU check
        try:
            import pynvml
            pynvml.nvmlInit()
            count = pynvml.nvmlDeviceGetCount()
            status.gpu_available = count > 0
            pynvml.nvmlShutdown()
        except Exception:
            try:
                import GPUtil
                status.gpu_available = len(GPUtil.getGPUs()) > 0
            except Exception:
                status.gpu_available = False

    def _generate_recommendations(self, status: EnvironmentStatus) -> None:
        """Generate actionable recommendations based on environment state."""
        if not status.ollama_installed:
            status.recommendations.append(
                "Ollama is not installed. Install it to enable local AI model execution."
            )
        elif not status.ollama_running:
            status.recommendations.append(
                "Ollama is installed but not running. Start the Ollama service to enable inference."
            )

        if status.ollama_running and status.models_installed == 0:
            status.recommendations.append(
                "No models are installed. Install at least one model to start using the AI Council."
            )

        if not status.gpu_available:
            status.recommendations.append(
                "No GPU detected. AI inference will run on CPU, which is slower. "
                "Consider using a machine with a dedicated GPU for better performance."
            )

    async def try_start_ollama(self) -> bool:
        """
        Attempt to start the Ollama service.
        Returns True if Ollama is now running.
        """
        try:
            system = platform.system()
            if system == "Windows":
                subprocess.Popen(
                    ["ollama", "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            elif system == "Darwin":
                subprocess.Popen(
                    ["ollama", "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                subprocess.Popen(
                    ["ollama", "serve"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

            # Wait briefly for startup
            await asyncio.sleep(2)

            # Verify
            from app.services.ollama_client import ollama_client
            svc_status = await ollama_client.get_status()
            return svc_status.available

        except Exception as e:
            logger.error("Failed to start Ollama: %s", e)
            return False

    async def get_model_recommendations(self) -> list[dict]:
        """Get model recommendations based on hardware capability."""
        try:
            from app.services.hardware_scanner import HardwareScanner
            from app.services.capability_scorer import capability_scorer

            scanner = HardwareScanner()
            scan_data = scanner.scan()
            score = capability_scorer.compute(scan_data)

            return [
                {
                    "name": model,
                    "recommended": True,
                    "reason": f"Recommended for {score.tier} ({score.recommended_model_size}) systems",
                }
                for model in score.recommended_models
            ]
        except Exception as e:
            logger.error("Failed to get model recommendations: %s", e)
            return []


# ── Singleton ─────────────────────────────────────────────────────────────────
ollama_guardian = OllamaGuardian()

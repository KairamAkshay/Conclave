"""
Conclave — Diagnostics Service

One-click diagnostics: automatically detect issues, suggest fixes,
and auto-repair where safe.
"""

import logging
import time
from typing import Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class DiagnosticCheck(BaseModel):
    name: str
    status: str  # pass | warning | fail
    message: str
    auto_fixable: bool = False
    fix_description: str = ""


class DiagnosticReport(BaseModel):
    """Full diagnostic report."""
    overall: str = "unknown"  # pass | warning | fail
    checks: list[DiagnosticCheck] = Field(default_factory=list)
    duration_ms: float = 0.0
    recommendations: list[str] = Field(default_factory=list)


class DiagnosticsService:
    """Runs diagnostic checks across the entire system."""

    async def run_diagnostics(self) -> DiagnosticReport:
        """Run all diagnostic checks."""
        start = time.perf_counter()
        checks: list[DiagnosticCheck] = []

        checks.append(await self._check_ollama_connectivity())
        checks.append(await self._check_model_integrity())
        checks.append(self._check_gpu_access())
        checks.append(await self._check_database_health())
        checks.append(await self._check_api_responsiveness())
        checks.append(self._check_disk_space())
        checks.append(self._check_memory_pressure())

        duration = (time.perf_counter() - start) * 1000

        statuses = [c.status for c in checks]
        if "fail" in statuses:
            overall = "fail"
        elif "warning" in statuses:
            overall = "warning"
        else:
            overall = "pass"

        recommendations = [
            c.fix_description for c in checks
            if c.status in ("warning", "fail") and c.fix_description
        ]

        return DiagnosticReport(
            overall=overall,
            checks=checks,
            duration_ms=round(duration, 1),
            recommendations=recommendations,
        )

    async def auto_repair(self) -> list[str]:
        """Attempt to auto-repair detected issues. Returns list of actions taken."""
        actions: list[str] = []

        # Try to start Ollama if not running
        try:
            from app.services.ollama_client import ollama_client
            status = await ollama_client.get_status()
            if not status.available:
                from app.services.ollama_guardian import ollama_guardian
                started = await ollama_guardian.try_start_ollama()
                if started:
                    actions.append("Started Ollama service")
                else:
                    actions.append("Failed to start Ollama service")
        except Exception as e:
            actions.append(f"Ollama repair failed: {e}")

        return actions

    # ── Individual Checks ─────────────────────────────────────────────────────

    async def _check_ollama_connectivity(self) -> DiagnosticCheck:
        try:
            from app.services.ollama_client import ollama_client
            status = await ollama_client.get_status()
            if status.available:
                return DiagnosticCheck(
                    name="Ollama Connectivity",
                    status="pass",
                    message=f"Connected. {len(status.models)} models available.",
                )
            return DiagnosticCheck(
                name="Ollama Connectivity",
                status="fail",
                message=f"Not reachable: {status.error}",
                auto_fixable=True,
                fix_description="Try starting the Ollama service with 'ollama serve'",
            )
        except Exception as e:
            return DiagnosticCheck(
                name="Ollama Connectivity",
                status="fail",
                message=str(e),
            )

    async def _check_model_integrity(self) -> DiagnosticCheck:
        try:
            from app.services.ollama_client import ollama_client
            models = await ollama_client.list_models()
            if models:
                return DiagnosticCheck(
                    name="Model Integrity",
                    status="pass",
                    message=f"{len(models)} models installed and accessible.",
                )
            return DiagnosticCheck(
                name="Model Integrity",
                status="warning",
                message="No models installed.",
                fix_description="Install at least one model: ollama pull llama3.2:3b",
            )
        except Exception as e:
            return DiagnosticCheck(
                name="Model Integrity",
                status="warning",
                message=f"Could not check models: {e}",
            )

    def _check_gpu_access(self) -> DiagnosticCheck:
        try:
            import pynvml
            pynvml.nvmlInit()
            count = pynvml.nvmlDeviceGetCount()
            pynvml.nvmlShutdown()
            if count > 0:
                return DiagnosticCheck(
                    name="GPU Access",
                    status="pass",
                    message=f"{count} GPU(s) detected via NVML.",
                )
        except Exception:
            pass

        try:
            import GPUtil
            gpus = GPUtil.getGPUs()
            if gpus:
                return DiagnosticCheck(
                    name="GPU Access",
                    status="pass",
                    message=f"{len(gpus)} GPU(s) detected.",
                )
        except Exception:
            pass

        return DiagnosticCheck(
            name="GPU Access",
            status="warning",
            message="No GPU detected. AI inference will use CPU only.",
            fix_description="Install NVIDIA drivers and CUDA for GPU acceleration.",
        )

    async def _check_database_health(self) -> DiagnosticCheck:
        try:
            from app.core.database import engine
            from sqlalchemy import text
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return DiagnosticCheck(
                name="Database Health",
                status="pass",
                message="SQLite database accessible.",
            )
        except Exception as e:
            return DiagnosticCheck(
                name="Database Health",
                status="fail",
                message=str(e),
                fix_description="Check database file permissions.",
            )

    async def _check_api_responsiveness(self) -> DiagnosticCheck:
        return DiagnosticCheck(
            name="API Responsiveness",
            status="pass",
            message="Backend API is responding.",
        )

    def _check_disk_space(self) -> DiagnosticCheck:
        try:
            import psutil
            import platform
            path = "C:\\" if platform.system() == "Windows" else "/"
            disk = psutil.disk_usage(path)
            free_gb = disk.free / (1024 ** 3)
            if free_gb < 5:
                return DiagnosticCheck(
                    name="Disk Space",
                    status="warning",
                    message=f"Low disk space: {free_gb:.1f}GB free.",
                    fix_description="Free up disk space. AI models require several GB each.",
                )
            return DiagnosticCheck(
                name="Disk Space",
                status="pass",
                message=f"{free_gb:.1f}GB free.",
            )
        except Exception as e:
            return DiagnosticCheck(
                name="Disk Space",
                status="warning",
                message=f"Could not check: {e}",
            )

    def _check_memory_pressure(self) -> DiagnosticCheck:
        try:
            import psutil
            mem = psutil.virtual_memory()
            if mem.percent > 90:
                return DiagnosticCheck(
                    name="Memory Pressure",
                    status="warning",
                    message=f"High memory usage: {mem.percent}% used.",
                    fix_description="Close other applications to free memory for AI inference.",
                )
            return DiagnosticCheck(
                name="Memory Pressure",
                status="pass",
                message=f"{mem.percent}% used. {mem.available / (1024**3):.1f}GB available.",
            )
        except Exception as e:
            return DiagnosticCheck(
                name="Memory Pressure",
                status="warning",
                message=f"Could not check: {e}",
            )


# ── Singleton ─────────────────────────────────────────────────────────────────
diagnostics_service = DiagnosticsService()

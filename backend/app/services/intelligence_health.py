"""
Conclave — Intelligence Health Service

Aggregated health monitoring dashboard for all Conclave subsystems.
Provides real-time status snapshots of Backend, Ollama, Models,
Hardware, GPU, Memory, and system errors.
"""

import logging
import time
from typing import Optional

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class ServiceHealth(BaseModel):
    name: str
    status: str  # ok | degraded | unavailable | unknown
    latency_ms: Optional[float] = None
    detail: str = ""


class IntelligenceHealthReport(BaseModel):
    """Full system health report."""
    overall_status: str = "unknown"  # ok | degraded | critical
    timestamp: str = ""
    services: list[ServiceHealth] = Field(default_factory=list)
    gpu_status: Optional[dict] = None
    memory_status: Optional[dict] = None
    errors: list[str] = Field(default_factory=list)
    uptime_seconds: float = 0.0


_start_time = time.time()


class IntelligenceHealthService:
    """Monitors health of all Conclave subsystems."""

    async def get_health_report(self) -> IntelligenceHealthReport:
        """Generate a comprehensive health report."""
        from datetime import datetime, timezone

        report = IntelligenceHealthReport(
            timestamp=datetime.now(timezone.utc).isoformat(),
            uptime_seconds=round(time.time() - _start_time, 2),
        )

        services: list[ServiceHealth] = []

        # Backend (always ok since we're serving the request)
        services.append(ServiceHealth(
            name="Backend API",
            status="ok",
            detail="FastAPI server running",
        ))

        # Database
        db_health = await self._check_database()
        services.append(db_health)

        # Ollama
        ollama_health = await self._check_ollama()
        services.append(ollama_health)

        # Models
        models_health = await self._check_models()
        services.append(models_health)

        # GPU
        gpu_status = self._check_gpu()
        report.gpu_status = gpu_status
        if gpu_status:
            services.append(ServiceHealth(
                name="GPU",
                status="ok" if gpu_status.get("available") else "unavailable",
                detail=gpu_status.get("name", "Not detected"),
            ))

        # Memory
        memory_status = self._check_memory()
        report.memory_status = memory_status
        if memory_status:
            usage = memory_status.get("usage_percent", 0)
            mem_status = "ok" if usage < 85 else ("degraded" if usage < 95 else "critical")
            services.append(ServiceHealth(
                name="Memory",
                status=mem_status,
                detail=f"{memory_status.get('available_gb', '?')}GB available ({usage}% used)",
            ))

        report.services = services

        # Determine overall status
        statuses = [s.status for s in services]
        if "critical" in statuses or all(s == "unavailable" for s in statuses[1:]):
            report.overall_status = "critical"
        elif "degraded" in statuses or "unavailable" in statuses:
            report.overall_status = "degraded"
        else:
            report.overall_status = "ok"

        return report

    async def _check_database(self) -> ServiceHealth:
        try:
            from app.core.database import engine
            from sqlalchemy import text
            start = time.perf_counter()
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            latency = (time.perf_counter() - start) * 1000
            return ServiceHealth(name="Database", status="ok", latency_ms=round(latency, 1), detail="SQLite connected")
        except Exception as e:
            return ServiceHealth(name="Database", status="unavailable", detail=str(e))

    async def _check_ollama(self) -> ServiceHealth:
        try:
            from app.services.ollama_client import ollama_client
            start = time.perf_counter()
            status = await ollama_client.get_status()
            latency = (time.perf_counter() - start) * 1000
            if status.available:
                return ServiceHealth(
                    name="Ollama",
                    status="ok",
                    latency_ms=round(latency, 1),
                    detail=f"{len(status.models)} models available",
                )
            return ServiceHealth(name="Ollama", status="unavailable", detail=status.error or "Not running")
        except Exception as e:
            return ServiceHealth(name="Ollama", status="unavailable", detail=str(e))

    async def _check_models(self) -> ServiceHealth:
        try:
            from app.services.ollama_client import ollama_client
            models = await ollama_client.list_models()
            if models:
                return ServiceHealth(
                    name="Models",
                    status="ok",
                    detail=f"{len(models)} installed: {', '.join(m.name for m in models[:3])}",
                )
            return ServiceHealth(name="Models", status="degraded", detail="No models installed")
        except Exception as e:
            return ServiceHealth(name="Models", status="unavailable", detail=str(e))

    def _check_gpu(self) -> Optional[dict]:
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode()
            pynvml.nvmlShutdown()
            return {
                "available": True,
                "name": name,
                "vram_total_gb": round(mem.total / (1024**3), 2),
                "vram_free_gb": round(mem.free / (1024**3), 2),
                "vram_used_percent": round((mem.used / mem.total) * 100, 1),
            }
        except Exception:
            return {"available": False, "name": "Not detected"}

    def _check_memory(self) -> Optional[dict]:
        try:
            import psutil
            mem = psutil.virtual_memory()
            return {
                "total_gb": round(mem.total / (1024**3), 2),
                "available_gb": round(mem.available / (1024**3), 2),
                "usage_percent": mem.percent,
            }
        except Exception:
            return None


# ── Singleton ─────────────────────────────────────────────────────────────────
intelligence_health = IntelligenceHealthService()

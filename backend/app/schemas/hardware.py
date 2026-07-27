"""
Conclave — Hardware Pydantic Schemas

Request/response schemas for the Hardware Intelligence module.
All schemas are ORM-compatible (from_attributes = True).
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ── Sub-schemas ───────────────────────────────────────────────────────────────

class CPUInfo(BaseModel):
    name: Optional[str] = None
    cores_physical: Optional[int] = None
    cores_logical: Optional[int] = None
    frequency_mhz: Optional[float] = None
    usage_percent: Optional[float] = None


class GPUInfo(BaseModel):
    available: bool = False
    name: Optional[str] = None
    vram_total_gb: Optional[float] = None
    vram_free_gb: Optional[float] = None
    cuda_available: bool = False
    cuda_version: Optional[str] = None
    cuda_device_count: int = 0


class MemoryInfo(BaseModel):
    total_gb: Optional[float] = None
    available_gb: Optional[float] = None
    usage_percent: Optional[float] = None


class DiskInfo(BaseModel):
    total_gb: Optional[float] = None
    free_gb: Optional[float] = None


class OllamaInfo(BaseModel):
    installed: bool = False
    version: Optional[str] = None
    running: bool = False
    models_count: int = 0


class AICapabilityInfo(BaseModel):
    score: float = Field(..., ge=0, le=100)
    tier: str
    tier_label: str
    description: str
    recommended_model_size: str
    recommended_models: list[str]
    max_model_size_gb: float
    can_run_vision: bool
    can_run_function_calling: bool
    can_run_coding: bool
    score_breakdown: dict[str, float]
    upgrade_suggestions: list[str]


# ── Main Response Schemas ─────────────────────────────────────────────────────

class HardwareScanResponse(BaseModel):
    """Full hardware scan result returned to the frontend."""

    id: str
    created_at: datetime
    os_name: str
    os_version: str
    os_architecture: Optional[str] = None
    hostname: Optional[str] = None
    python_version: Optional[str] = None
    cpu: CPUInfo
    gpu: GPUInfo
    memory: MemoryInfo
    disk: DiskInfo
    ollama: OllamaInfo
    ai_capability: AICapabilityInfo

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_with_capability(
        cls,
        record,
        capability: dict,
    ) -> "HardwareScanResponse":
        """Build a full response from a DB record + computed capability dict."""
        return cls(
            id=record.id,
            created_at=record.created_at,
            os_name=record.os_name,
            os_version=record.os_version,
            os_architecture=record.os_architecture,
            hostname=record.hostname,
            python_version=record.python_version,
            cpu=CPUInfo(
                name=record.cpu_name,
                cores_physical=record.cpu_cores_physical,
                cores_logical=record.cpu_cores_logical,
                frequency_mhz=record.cpu_frequency_mhz,
                usage_percent=record.cpu_usage_percent,
            ),
            gpu=GPUInfo(
                available=record.gpu_available,
                name=record.gpu_name,
                vram_total_gb=record.gpu_vram_total_gb,
                vram_free_gb=record.gpu_vram_free_gb,
                cuda_available=record.cuda_available,
                cuda_version=record.cuda_version,
                cuda_device_count=record.cuda_device_count or 0,
            ),
            memory=MemoryInfo(
                total_gb=record.ram_total_gb,
                available_gb=record.ram_available_gb,
                usage_percent=record.ram_usage_percent,
            ),
            disk=DiskInfo(
                total_gb=record.disk_total_gb,
                free_gb=record.disk_free_gb,
            ),
            ollama=OllamaInfo(
                installed=record.ollama_installed,
                version=record.ollama_version,
                running=record.ollama_running,
            ),
            ai_capability=AICapabilityInfo(**capability),
        )


class HardwareScanSummary(BaseModel):
    """Lightweight summary for list/history views."""

    id: str
    created_at: datetime
    ai_capability_score: Optional[float] = None
    ai_capability_tier: Optional[str] = None
    os_name: Optional[str] = None
    cpu_name: Optional[str] = None
    gpu_name: Optional[str] = None
    ram_total_gb: Optional[float] = None
    gpu_vram_total_gb: Optional[float] = None

    model_config = {"from_attributes": True}

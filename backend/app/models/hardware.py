"""
Conclave — Hardware Scan ORM Model

Stores results of hardware detection scans.
Each scan is a point-in-time snapshot of the system's capabilities.
"""

from sqlalchemy import Boolean, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class HardwareScan(BaseModel):
    """
    Represents one complete hardware detection scan.
    New scans are created on each detection run; history is preserved.
    """

    __tablename__ = "hardware_scans"

    # ── System ────────────────────────────────────────────────────────────────
    os_name: Mapped[str] = mapped_column(String(64), nullable=False)
    os_version: Mapped[str] = mapped_column(String(128), nullable=False)
    os_architecture: Mapped[str] = mapped_column(String(32), nullable=True)
    hostname: Mapped[str] = mapped_column(String(255), nullable=True)
    python_version: Mapped[str] = mapped_column(String(32), nullable=True)

    # ── CPU ───────────────────────────────────────────────────────────────────
    cpu_name: Mapped[str] = mapped_column(String(256), nullable=True)
    cpu_cores_physical: Mapped[int] = mapped_column(Integer, nullable=True)
    cpu_cores_logical: Mapped[int] = mapped_column(Integer, nullable=True)
    cpu_frequency_mhz: Mapped[float] = mapped_column(Float, nullable=True)
    cpu_usage_percent: Mapped[float] = mapped_column(Float, nullable=True)

    # ── Memory ────────────────────────────────────────────────────────────────
    ram_total_gb: Mapped[float] = mapped_column(Float, nullable=True)
    ram_available_gb: Mapped[float] = mapped_column(Float, nullable=True)
    ram_usage_percent: Mapped[float] = mapped_column(Float, nullable=True)

    # ── GPU ───────────────────────────────────────────────────────────────────
    gpu_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    gpu_name: Mapped[str] = mapped_column(String(256), nullable=True)
    gpu_vram_total_gb: Mapped[float] = mapped_column(Float, nullable=True)
    gpu_vram_free_gb: Mapped[float] = mapped_column(Float, nullable=True)
    cuda_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cuda_version: Mapped[str] = mapped_column(String(32), nullable=True)
    cuda_device_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # ── Disk ──────────────────────────────────────────────────────────────────
    disk_total_gb: Mapped[float] = mapped_column(Float, nullable=True)
    disk_free_gb: Mapped[float] = mapped_column(Float, nullable=True)

    # ── Services ──────────────────────────────────────────────────────────────
    ollama_installed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ollama_version: Mapped[str] = mapped_column(String(64), nullable=True)
    ollama_running: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # ── AI Capability Score ───────────────────────────────────────────────────
    ai_capability_score: Mapped[float] = mapped_column(
        Float,
        nullable=True,
        comment="Computed 0-100 score representing the system's AI inference capability",
    )
    ai_capability_tier: Mapped[str] = mapped_column(
        String(32),
        nullable=True,
        comment="minimal | basic | capable | powerful | extreme",
    )

    # ── Raw Data ──────────────────────────────────────────────────────────────
    raw_data: Mapped[str] = mapped_column(
        Text,
        nullable=True,
        comment="Full JSON snapshot of the scan for auditing",
    )

    def __repr__(self) -> str:
        return (
            f"<HardwareScan id={self.id[:8]} "
            f"tier={self.ai_capability_tier} "
            f"score={self.ai_capability_score}>"
        )

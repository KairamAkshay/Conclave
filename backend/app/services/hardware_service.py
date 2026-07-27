"""
Conclave — Hardware Service

Orchestrates the hardware scanner and capability scorer,
persists results to the database, and provides query methods.
"""

import logging
from typing import Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.hardware import HardwareScan
from app.services.capability_scorer import CapabilityScorer
from app.services.hardware_scanner import HardwareScanner

logger = logging.getLogger(__name__)

_scanner = HardwareScanner()
_scorer = CapabilityScorer()


class HardwareService:
    """
    Service layer for hardware detection operations.
    All DB interactions go through here — endpoints never touch the ORM directly.
    """

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def run_scan(self) -> HardwareScan:
        """
        Execute a full hardware scan, compute the AI capability score,
        persist the result to the database, and return the ORM model.
        """
        logger.info("Running hardware scan...")

        # 1. Scan hardware
        scan_data = _scanner.scan()

        # 2. Compute capability score
        capability = _scorer.compute(scan_data)

        # 3. Persist to database
        record = HardwareScan(
            # System
            os_name=scan_data.os_name,
            os_version=scan_data.os_version,
            os_architecture=scan_data.os_architecture,
            hostname=scan_data.hostname,
            python_version=scan_data.python_version,
            # CPU
            cpu_name=scan_data.cpu.name,
            cpu_cores_physical=scan_data.cpu.cores_physical,
            cpu_cores_logical=scan_data.cpu.cores_logical,
            cpu_frequency_mhz=scan_data.cpu.frequency_mhz,
            cpu_usage_percent=scan_data.cpu.usage_percent,
            # Memory
            ram_total_gb=scan_data.memory.total_gb,
            ram_available_gb=scan_data.memory.available_gb,
            ram_usage_percent=scan_data.memory.usage_percent,
            # GPU
            gpu_available=scan_data.gpu.available,
            gpu_name=scan_data.gpu.name,
            gpu_vram_total_gb=scan_data.gpu.vram_total_gb,
            gpu_vram_free_gb=scan_data.gpu.vram_free_gb,
            cuda_available=scan_data.gpu.cuda_available,
            cuda_version=scan_data.gpu.cuda_version,
            cuda_device_count=scan_data.gpu.cuda_device_count,
            # Disk
            disk_total_gb=scan_data.disk.total_gb,
            disk_free_gb=scan_data.disk.free_gb,
            # Ollama
            ollama_installed=scan_data.ollama.installed,
            ollama_version=scan_data.ollama.version,
            ollama_running=scan_data.ollama.running,
            # AI Capability
            ai_capability_score=capability.score,
            ai_capability_tier=capability.tier,
            # Raw snapshot
            raw_data=_scanner.to_raw_json(scan_data),
        )

        self.db.add(record)
        await self.db.flush()  # Get ID without committing yet
        await self.db.refresh(record)

        logger.info(
            "Hardware scan persisted — id=%s score=%.1f tier=%s",
            record.id, record.ai_capability_score, record.ai_capability_tier,
        )
        return record

    async def get_latest_scan(self) -> Optional[HardwareScan]:
        """Return the most recent hardware scan record."""
        stmt = (
            select(HardwareScan)
            .order_by(desc(HardwareScan.created_at))
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_scan_by_id(self, scan_id: str) -> Optional[HardwareScan]:
        """Return a specific scan by ID."""
        stmt = select(HardwareScan).where(HardwareScan.id == scan_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_scan_history(
        self, limit: int = 10, offset: int = 0
    ) -> tuple[list[HardwareScan], int]:
        """Return paginated scan history and total count."""
        from sqlalchemy import func

        count_stmt = select(func.count()).select_from(HardwareScan)
        total = (await self.db.execute(count_stmt)).scalar_one()

        stmt = (
            select(HardwareScan)
            .order_by(desc(HardwareScan.created_at))
            .limit(limit)
            .offset(offset)
        )
        result = await self.db.execute(stmt)
        scans = list(result.scalars().all())

        return scans, total

    async def get_capability_details(
        self, scan: HardwareScan
    ) -> dict:
        """
        Re-compute full capability details from a stored scan.
        Used to return rich recommendation data not stored in the DB.
        """
        from app.services.hardware_scanner import (
            CPUData, DiskData, GPUData, HardwareScanData,
            MemoryData, OllamaData
        )

        # Reconstruct scan data from DB record
        scan_data = HardwareScanData(
            os_name=scan.os_name or "",
            os_version=scan.os_version or "",
            os_architecture=scan.os_architecture,
            hostname=scan.hostname,
            python_version=scan.python_version,
            cpu=CPUData(
                name=scan.cpu_name,
                cores_physical=scan.cpu_cores_physical,
                cores_logical=scan.cpu_cores_logical,
                frequency_mhz=scan.cpu_frequency_mhz,
            ),
            gpu=GPUData(
                available=scan.gpu_available,
                name=scan.gpu_name,
                vram_total_gb=scan.gpu_vram_total_gb,
                vram_free_gb=scan.gpu_vram_free_gb,
                cuda_available=scan.cuda_available,
                cuda_version=scan.cuda_version,
                cuda_device_count=scan.cuda_device_count or 0,
            ),
            memory=MemoryData(
                total_gb=scan.ram_total_gb,
                available_gb=scan.ram_available_gb,
                usage_percent=scan.ram_usage_percent,
            ),
            disk=DiskData(
                total_gb=scan.disk_total_gb,
                free_gb=scan.disk_free_gb,
            ),
            ollama=OllamaData(
                installed=scan.ollama_installed,
                version=scan.ollama_version,
                running=scan.ollama_running,
            ),
        )

        capability = _scorer.compute(scan_data)
        return {
            "score": capability.score,
            "tier": capability.tier,
            "tier_label": capability.tier_label,
            "description": capability.description,
            "recommended_model_size": capability.recommended_model_size,
            "recommended_models": capability.recommended_models,
            "max_model_size_gb": capability.max_model_size_gb,
            "can_run_vision": capability.can_run_vision,
            "can_run_function_calling": capability.can_run_function_calling,
            "can_run_coding": capability.can_run_coding,
            "score_breakdown": capability.score_breakdown,
            "upgrade_suggestions": capability.upgrade_suggestions,
        }

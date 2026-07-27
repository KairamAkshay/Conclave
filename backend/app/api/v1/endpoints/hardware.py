"""
Conclave — Hardware Intelligence Endpoints

POST /api/v1/hardware/scan          → Run a new hardware scan
GET  /api/v1/hardware/latest        → Get latest scan result (full)
GET  /api/v1/hardware/history       → Paginated scan history
GET  /api/v1/hardware/{scan_id}     → Get a specific scan by ID
"""

import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.schemas.hardware import HardwareScanResponse, HardwareScanSummary
from app.services.hardware_service import HardwareService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/scan",
    response_model=SuccessResponse[HardwareScanResponse],
    summary="Run hardware scan",
    description=(
        "Performs a full hardware detection scan, computes the AI Capability Score, "
        "and persists the result. Returns the complete scan with recommendations."
    ),
)
async def run_hardware_scan(
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse[HardwareScanResponse]:
    service = HardwareService(db)
    record = await service.run_scan()
    capability = await service.get_capability_details(record)
    response = HardwareScanResponse.from_orm_with_capability(record, capability)
    return SuccessResponse(
        data=response,
        message="Hardware scan completed successfully",
    )


@router.get(
    "/latest",
    response_model=SuccessResponse[HardwareScanResponse],
    summary="Get latest hardware scan",
    description=(
        "Returns the most recent hardware scan with full AI capability details. "
        "If no scan exists, triggers a new one automatically."
    ),
)
async def get_latest_scan(
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse[HardwareScanResponse]:
    service = HardwareService(db)
    record = await service.get_latest_scan()

    if record is None:
        # Auto-scan on first request
        logger.info("No scan found — triggering initial hardware scan")
        record = await service.run_scan()

    capability = await service.get_capability_details(record)
    response = HardwareScanResponse.from_orm_with_capability(record, capability)
    return SuccessResponse(data=response)


@router.get(
    "/history",
    response_model=PaginatedResponse[HardwareScanSummary],
    summary="Hardware scan history",
    description="Returns a paginated list of all previous hardware scan summaries.",
)
async def get_scan_history(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=10, ge=1, le=50, description="Results per page"),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[HardwareScanSummary]:
    service = HardwareService(db)
    offset = (page - 1) * page_size
    scans, total = await service.get_scan_history(limit=page_size, offset=offset)
    summaries = [HardwareScanSummary.model_validate(s) for s in scans]
    return PaginatedResponse.build(
        data=summaries,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{scan_id}",
    response_model=SuccessResponse[HardwareScanResponse],
    summary="Get scan by ID",
    description="Returns a specific hardware scan by its UUID.",
)
async def get_scan_by_id(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
) -> SuccessResponse[HardwareScanResponse]:
    service = HardwareService(db)
    record = await service.get_scan_by_id(scan_id)

    if record is None:
        raise NotFoundError(f"Hardware scan '{scan_id}' not found")

    capability = await service.get_capability_details(record)
    response = HardwareScanResponse.from_orm_with_capability(record, capability)
    return SuccessResponse(data=response)

"""
Conclave — Common/Shared Pydantic Schemas

Shared response envelopes and pagination structures used across all endpoints.
"""

from typing import Any, Generic, List, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    """Standard success response envelope."""

    success: bool = True
    data: T
    message: str | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated response envelope."""

    success: bool = True
    data: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int

    @classmethod
    def build(
        cls,
        data: List[T],
        total: int,
        page: int,
        page_size: int,
    ) -> "PaginatedResponse[T]":
        import math
        return cls(
            data=data,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if page_size > 0 else 0,
        )


class ErrorResponse(BaseModel):
    """Standard error response envelope."""

    success: bool = False
    error: str
    message: str
    details: Any = None
    request_id: str | None = None


class HealthStatus(BaseModel):
    """Health check response."""

    status: str = Field(..., description="ok | degraded | down")
    version: str
    environment: str
    services: dict[str, str] = Field(
        default_factory=dict,
        description="Service name → status (ok | unavailable)"
    )
    uptime_seconds: float | None = None


class ServiceStatus(BaseModel):
    """Status of an individual service."""

    name: str
    status: str  # ok | unavailable | degraded
    latency_ms: float | None = None
    detail: str | None = None

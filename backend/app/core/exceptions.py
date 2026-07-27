"""
Conclave Backend — Global Exception Handlers & Custom Exceptions

Defines the exception hierarchy and maps exceptions to consistent HTTP responses.
All errors return a standard { "error": ..., "detail": ..., "request_id": ... } envelope.
"""

import logging
from typing import Any

from fastapi import HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import request_id_var

logger = logging.getLogger(__name__)


# ── Custom Exception Hierarchy ────────────────────────────────────────────────

class ConclaveError(Exception):
    """Base exception for all Conclave-specific errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "INTERNAL_ERROR"
    message: str = "An unexpected error occurred"

    def __init__(self, message: str | None = None, **kwargs: Any) -> None:
        self.message = message or self.message
        self.extra = kwargs
        super().__init__(self.message)


class NotFoundError(ConclaveError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"
    message = "Resource not found"


class ValidationError(ConclaveError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    error_code = "VALIDATION_ERROR"
    message = "Input validation failed"


class AuthenticationError(ConclaveError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "AUTHENTICATION_FAILED"
    message = "Authentication required"


class AuthorizationError(ConclaveError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "ACCESS_DENIED"
    message = "You do not have permission to perform this action"


class ConflictError(ConclaveError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "CONFLICT"
    message = "Resource already exists"


class ServiceUnavailableError(ConclaveError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "SERVICE_UNAVAILABLE"
    message = "A required service is temporarily unavailable"


class OllamaError(ServiceUnavailableError):
    error_code = "OLLAMA_UNAVAILABLE"
    message = "Ollama service is not reachable"


class HardwareScanError(ConclaveError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code = "HARDWARE_SCAN_FAILED"
    message = "Failed to scan hardware"


# ── Response Builder ──────────────────────────────────────────────────────────

def _error_response(
    status_code: int,
    error_code: str,
    message: str,
    details: Any = None,
) -> JSONResponse:
    content: dict[str, Any] = {
        "error": error_code,
        "message": message,
        "request_id": request_id_var.get(""),
    }
    if details is not None:
        content["details"] = details

    return JSONResponse(status_code=status_code, content=content)


# ── Exception Handlers ────────────────────────────────────────────────────────

async def conclave_exception_handler(
    request: Request, exc: ConclaveError
) -> JSONResponse:
    logger.warning(
        "Application error: %s — %s",
        exc.error_code,
        exc.message,
        exc_info=False,
    )
    return _error_response(exc.status_code, exc.error_code, exc.message)


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    logger.warning("HTTP %s: %s %s", exc.status_code, request.method, request.url)
    return _error_response(
        exc.status_code,
        f"HTTP_{exc.status_code}",
        str(exc.detail),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = exc.errors()
    logger.warning("Validation error on %s %s: %s", request.method, request.url, errors)
    return _error_response(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        "VALIDATION_ERROR",
        "Request validation failed",
        details=errors,
    )


async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.exception(
        "Unhandled exception on %s %s", request.method, request.url, exc_info=exc
    )
    return _error_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "INTERNAL_ERROR",
        "An unexpected error occurred. Please try again later.",
    )

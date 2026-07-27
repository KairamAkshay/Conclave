"""
Conclave Backend — Middleware Stack

Registers middleware in the correct order (outermost to innermost):
1. Security Headers
2. Request ID injection
3. Request logging
4. CORS (handled by FastAPI directly)
"""

import logging
import time

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.core.config import settings
from app.core.logging import generate_request_id, set_request_id

logger = logging.getLogger(__name__)


# ── Request ID Middleware ─────────────────────────────────────────────────────

class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Injects a unique X-Request-ID into every request and response.
    Enables distributed tracing and log correlation.
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or generate_request_id()
        set_request_id(request_id)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


# ── Request Logging Middleware ────────────────────────────────────────────────

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Logs every incoming request and outgoing response with timing.
    Skips noisy health check endpoints to keep logs clean.
    """

    SKIP_PATHS = {"/health", "/api/v1/health", "/favicon.ico"}

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if request.url.path in self.SKIP_PATHS:
            return await call_next(request)

        start = time.perf_counter()

        logger.info(
            "-> %s %s",
            request.method,
            request.url.path,
        )

        response = await call_next(request)

        duration_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "<- %s %s %dms",
            response.status_code,
            request.url.path,
            duration_ms,
        )

        response.headers["X-Response-Time-Ms"] = f"{duration_ms:.2f}"
        return response


# ── Security Headers Middleware ───────────────────────────────────────────────

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Adds production security headers to every response.
    In production these headers defend against XSS, clickjacking, and MIME sniffing.
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=()"
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )
        return response


# ── Registration Helper ───────────────────────────────────────────────────────

def register_middleware(app: FastAPI) -> None:
    """
    Register all middleware on the FastAPI app.
    Order matters: middleware is applied in reverse registration order
    (last registered = outermost wrapper).
    """

    # CORS — must be added before custom middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Response-Time-Ms"],
    )

    # Security headers
    app.add_middleware(SecurityHeadersMiddleware)

    # Request timing & logging
    app.add_middleware(RequestLoggingMiddleware)

    # Request ID (outermost — runs first on request, last on response)
    app.add_middleware(RequestIDMiddleware)

"""
Conclave Backend — Structured Logging

Provides structured JSON logging in production and readable text in development.
Uses Python's standard logging module extended with contextvars for request tracing.
"""

import logging
import sys
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any

# Context variable for per-request correlation IDs
request_id_var: ContextVar[str] = ContextVar("request_id", default="")


class ConclaveFormatter(logging.Formatter):
    """
    Custom formatter that outputs structured JSON logs in production
    and colored, human-readable output in development.
    """

    LEVEL_COLORS = {
        "DEBUG": "\033[36m",     # Cyan
        "INFO": "\033[32m",      # Green
        "WARNING": "\033[33m",   # Yellow
        "ERROR": "\033[31m",     # Red
        "CRITICAL": "\033[35m",  # Magenta
    }
    RESET = "\033[0m"

    def __init__(self, fmt: str = "text") -> None:
        super().__init__()
        self.fmt = fmt

    def format(self, record: logging.LogRecord) -> str:
        request_id = request_id_var.get("")

        if self.fmt == "json":
            import json
            log_entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
            }
            if request_id:
                log_entry["request_id"] = request_id
            if record.exc_info:
                log_entry["exception"] = self.formatException(record.exc_info)
            return json.dumps(log_entry)

        # ── Text format (development) ─────────────────────────────────────────
        color = self.LEVEL_COLORS.get(record.levelname, "")
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
        rid = f" [{request_id[:8]}]" if request_id else ""
        msg = record.getMessage()

        output = (
            f"{color}[{ts}] {record.levelname:<8}{self.RESET} "
            f"{record.name}{rid} — {msg}"
        )
        if record.exc_info:
            output += f"\n{self.formatException(record.exc_info)}"
        return output


def setup_logging(level: str = "INFO", fmt: str = "text") -> None:
    """
    Configure application-wide logging. Call once at startup.

    Args:
        level: Log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        fmt: Output format — 'json' for production, 'text' for development
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)

    # Remove existing handlers
    root_logger.handlers.clear()

    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(numeric_level)
    handler.setFormatter(ConclaveFormatter(fmt=fmt))
    root_logger.addHandler(handler)

    # Suppress noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

    logger = logging.getLogger(__name__)
    logger.info(
        "Logging initialized",
        extra={"level": level, "format": fmt},
    )


def get_logger(name: str) -> logging.Logger:
    """Return a named logger. Use module __name__ as convention."""
    return logging.getLogger(name)


def generate_request_id() -> str:
    """Generate a unique request correlation ID."""
    return str(uuid.uuid4())


def set_request_id(request_id: str) -> None:
    """Set the current request ID in context."""
    request_id_var.set(request_id)

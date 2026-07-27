"""
Conclave — Base ORM Mixin

Provides shared columns for all models:
- id (UUID primary key)
- created_at / updated_at (auto-managed timestamps)
- soft delete support via deleted_at
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    """Adds created_at and updated_at to any model."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
        server_default=func.now(),
        nullable=False,
        index=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
        server_default=func.now(),
        onupdate=_now,
        nullable=False,
    )


class UUIDMixin:
    """Adds a UUID primary key to any model."""

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        index=True,
    )


class BaseModel(UUIDMixin, TimestampMixin, Base):
    """
    Abstract base for all Conclave ORM models.
    Inherit from this instead of Base directly.
    """

    __abstract__ = True

    def to_dict(self) -> dict:
        """Return a plain dictionary representation of the model."""
        return {
            col.name: getattr(self, col.name)
            for col in self.__table__.columns
        }

"""
Conclave Backend — Database Engine

Async SQLAlchemy engine with connection pooling.
Uses aiosqlite for development and asyncpg for production (PostgreSQL).
"""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """
    Declarative base class for all SQLAlchemy ORM models.
    Centralizes metadata and naming conventions.
    """

    pass


# ── Engine ────────────────────────────────────────────────────────────────────
# SQLite for development, PostgreSQL for production
_engine_kwargs: dict = {
    "echo": settings.DATABASE_ECHO,
    "future": True,
}

# Connection pooling only applies to non-SQLite backends
if "sqlite" not in settings.DATABASE_URL:
    _engine_kwargs.update(
        {
            "pool_size": settings.DATABASE_POOL_SIZE,
            "max_overflow": settings.DATABASE_MAX_OVERFLOW,
            "pool_pre_ping": True,  # Test connections before use
            "pool_recycle": 3600,   # Recycle connections every hour
        }
    )

engine = create_async_engine(settings.DATABASE_URL, **_engine_kwargs)

# ── Session Factory ───────────────────────────────────────────────────────────
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ── Dependency ────────────────────────────────────────────────────────────────
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an async database session.
    Automatically commits on success and rolls back on exception.

    Usage:
        @router.get("/example")
        async def example(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ── Lifecycle ─────────────────────────────────────────────────────────────────
async def create_tables() -> None:
    """Create all tables defined in ORM models. Used for development only."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")


async def dispose_engine() -> None:
    """Cleanly dispose the engine connection pool on shutdown."""
    await engine.dispose()
    logger.info("Database engine disposed")


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Context manager version of get_db for use outside FastAPI request context.
    Useful for background tasks and CLI scripts.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

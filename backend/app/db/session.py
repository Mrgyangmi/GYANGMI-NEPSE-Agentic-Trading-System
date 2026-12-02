"""Async MySQL engine and session factory."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings

# Every connection works in UTC so CURRENT_TIMESTAMP and stored values agree.
MYSQL_CONNECT_ARGS = {"init_command": "SET time_zone = '+00:00'"}


@lru_cache
def get_engine(url: str | None = None) -> AsyncEngine:
    return create_async_engine(
        url or get_settings().database_url,
        pool_pre_ping=True,
        pool_recycle=3600,  # stay under MySQL's wait_timeout
        connect_args=MYSQL_CONNECT_ARGS,
    )


@lru_cache
def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with get_sessionmaker()() as session:
        yield session


async def ping_database(url: str | None = None, timeout_s: float = 3.0) -> tuple[bool, str | None]:
    """Return (ok, error_message). Never raises."""
    try:
        async with asyncio.timeout(timeout_s):
            async with get_engine(url).connect() as conn:
                await conn.execute(text("SELECT 1"))
        return True, None
    except Exception as exc:  # noqa: BLE001 - health check must not raise
        return False, type(exc).__name__

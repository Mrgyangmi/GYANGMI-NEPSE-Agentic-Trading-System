"""Integration tests against a REAL MySQL 8 (run: pytest -m integration).

Requires DATABASE_URL to point at a migrated database (alembic upgrade head).
Rows written here are rolled back; nothing is left behind.
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.enums import DataState
from app.core.timeutil import NEPAL_TZ, utcnow
from app.db.session import MYSQL_CONNECT_ARGS, ping_database
from app.models import AuditLog, DataSource, HistoricalCandle, Instrument, TradingAgent

pytestmark = pytest.mark.integration

URL = os.environ.get("DATABASE_URL")


@pytest.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    """Fresh engine per test: pooled connections must not outlive the test's event loop."""
    if not URL:
        pytest.skip("DATABASE_URL not set")
    eng = create_async_engine(URL, poolclass=NullPool, connect_args=MYSQL_CONNECT_ARGS)
    yield eng
    await eng.dispose()


async def test_database_reachable(engine: AsyncEngine) -> None:
    ok, err = await ping_database(URL)
    assert ok, err


async def test_seed_contains_agents_and_no_market_data(engine: AsyncEngine) -> None:
    async with engine.connect() as conn:
        n_agents = (await conn.execute(select(func.count()).select_from(TradingAgent))).scalar()
        n_prod = (
            await conn.execute(
                select(func.count()).select_from(DataSource).where(DataSource.is_production_source)
            )
        ).scalar()
        n_bars = (await conn.execute(select(func.count()).select_from(HistoricalCandle))).scalar()
    assert n_agents == 8
    assert n_prod == 0
    assert n_bars == 0


async def test_timestamps_round_trip_as_aware_utc(engine: AsyncEngine) -> None:
    """MySQL DATETIME has no zone: we must store UTC and read back aware UTC."""
    nepal_ts = datetime(2026, 12, 2, 11, 0, 0, 123456, tzinfo=NEPAL_TZ)
    async with AsyncSession(engine) as s, s.begin():
        row = AuditLog(actor="integration-test", action="tz-check", occurred_at=nepal_ts)
        s.add(row)
        await s.flush()
        explicit_id = row.id
        defaulted = AuditLog(actor="integration-test", action="tz-default", details={})
        s.add(defaulted)
        await s.flush()
        defaulted_id = defaulted.id
        s.expire_all()

        got = (await s.execute(select(AuditLog).where(AuditLog.id == explicit_id))).scalar_one()
        assert got.occurred_at.tzinfo is not None
        assert got.occurred_at == nepal_ts  # same instant
        assert got.occurred_at.utcoffset() == timedelta(0)
        assert (got.occurred_at.hour, got.occurred_at.minute) == (5, 15)  # 11:00 NPT = 05:15 UTC

        got2 = (await s.execute(select(AuditLog).where(AuditLog.id == defaulted_id))).scalar_one()
        # Server default CURRENT_TIMESTAMP(6) must be UTC (session time_zone '+00:00').
        assert abs(got2.occurred_at - utcnow()) < timedelta(minutes=1)
        await s.rollback()


async def test_naive_datetime_refused(engine: AsyncEngine) -> None:
    async with AsyncSession(engine) as s, s.begin():
        s.add(AuditLog(actor="t", action="naive", occurred_at=datetime(2026, 1, 1)))  # noqa: DTZ001
        with pytest.raises(Exception, match="Naive datetime refused"):
            await s.flush()
        await s.rollback()


async def test_check_constraints_enforced(engine: AsyncEngine) -> None:
    """MySQL >= 8.0.16 enforces CHECK constraints; verify ours actually bite."""
    async with AsyncSession(engine) as s, s.begin():
        src = (await s.execute(select(DataSource).limit(1))).scalar_one()
        inst = Instrument(
            symbol="TESTONLY", name="Test fixture (not real)", instrument_type="equity"
        )
        s.add(inst)
        await s.flush()
        now = datetime.now(UTC)
        bad = HistoricalCandle(
            instrument_id=inst.id,
            source_id=src.id,
            timeframe="1d",
            bar_start=now,
            open=Decimal(1),
            high=Decimal(1),
            low=Decimal(2),  # high < low -> must be rejected
            close=Decimal(1),
            volume=0,
            data_state=DataState.HISTORICAL,
            fetched_at=now,
        )
        s.add(bad)
        with pytest.raises(DBAPIError):
            await s.flush()
        await s.rollback()

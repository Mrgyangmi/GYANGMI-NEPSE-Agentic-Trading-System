"""Integration tests against a REAL PostgreSQL (run: pytest -m integration).

Requires DATABASE_URL to point at a migrated database (alembic upgrade head).
"""

from __future__ import annotations

import os

import pytest
from sqlalchemy import func, select

from app.db.session import get_engine, ping_database
from app.models import DataSource, HistoricalCandle, TradingAgent

pytestmark = pytest.mark.integration

URL = os.environ.get("DATABASE_URL")


@pytest.fixture(autouse=True)
def _require_db() -> None:
    if not URL:
        pytest.skip("DATABASE_URL not set")


async def test_database_reachable() -> None:
    ok, err = await ping_database(URL)
    assert ok, err


async def test_seed_contains_agents_and_no_market_data() -> None:
    async with get_engine(URL).connect() as conn:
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

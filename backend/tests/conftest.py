"""Test fixtures.

These are unit tests. They use NO market data at all — the point of Phase 1 tests is to
prove the system reports UNAVAILABLE rather than inventing numbers.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def offline_settings() -> Settings:
    """Settings pointing at ports where nothing is listening."""
    return Settings(
        database_url="postgresql+psycopg://nobody:nothing@127.0.0.1:1/none",
        redis_url="redis://127.0.0.1:1/0",
        live_trading_enabled=False,
    )


@pytest.fixture
def client(offline_settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(offline_settings)) as c:
        yield c

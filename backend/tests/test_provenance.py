from __future__ import annotations

from datetime import date, datetime

import pytest
from pydantic import ValidationError

from app.core.enums import ConnectionStatus, DataState, MarketDataType
from app.core.timeutil import utcnow
from app.data.providers.base import ProvenancedRecord, Quote
from app.data.providers.unconfigured import UnconfiguredProvider


def _rec(**kw: object) -> ProvenancedRecord[Quote]:
    base: dict[str, object] = dict(
        provider="x",
        symbol="ABC",
        data_type=MarketDataType.QUOTE,
        data_state=DataState.UNAVAILABLE,
        as_of=None,
        fetched_at=utcnow(),
        freshness_seconds=None,
        source_reference=None,
        connection_status=ConnectionStatus.NOT_CONFIGURED,
        payload=None,
    )
    base.update(kw)
    return ProvenancedRecord[Quote].model_validate(base)


def test_unavailable_cannot_carry_payload() -> None:
    with pytest.raises(ValidationError, match="must not carry a payload"):
        _rec(payload=Quote(last_price=1.0))


def test_data_state_with_no_payload_rejected() -> None:
    with pytest.raises(ValidationError, match="use UNAVAILABLE"):
        _rec(data_state=DataState.DELAYED)


def test_data_requires_as_of() -> None:
    with pytest.raises(ValidationError, match="as_of"):
        _rec(data_state=DataState.DELAYED, payload=Quote(last_price=1.0))


def test_naive_timestamps_rejected() -> None:
    with pytest.raises(ValidationError, match="timezone-aware"):
        _rec(fetched_at=datetime(2026, 1, 1))  # noqa: DTZ001 - deliberately naive


async def test_unconfigured_provider_never_returns_data() -> None:
    p = UnconfiguredProvider("t", "Test", "official", "Set it up.")
    q = await p.get_quote("ABC")
    assert q.data_state is DataState.UNAVAILABLE
    assert q.payload is None
    assert q.message and "Set it up." in q.message
    bars = await p.get_ohlcv("ABC", "1d", date(2026, 1, 1), date(2026, 2, 1))
    assert bars.data_state is DataState.UNAVAILABLE
    assert bars.payload is None
    st = await p.status()
    assert st.connection is ConnectionStatus.NOT_CONFIGURED
    assert st.capabilities == []

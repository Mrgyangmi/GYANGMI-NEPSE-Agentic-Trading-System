"""Market session status. Returns UNKNOWN until sessions & holidays are verified."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel

from app.core.timeutil import NEPAL_TZ
from app.market.rules import MarketRules


class MarketSessionState(StrEnum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    UNKNOWN = "UNKNOWN"


class MarketSessionStatus(BaseModel):
    state: MarketSessionState
    nepal_time: datetime
    reason: str


def market_session_status(rules: MarketRules, now_utc: datetime) -> MarketSessionStatus:
    nepal_time = now_utc.astimezone(NEPAL_TZ)
    missing = [k for k in ("trading_days", "trading_sessions", "holidays") if rules.get(k) is None]
    if missing:
        return MarketSessionStatus(
            state=MarketSessionState.UNKNOWN,
            nepal_time=nepal_time,
            reason="Unverified market rules: " + ", ".join(missing),
        )
    # Session evaluation is implemented once the rule value schema is fixed against the
    # official NEPSE notice (Phase 2). Until then we refuse to guess.
    return MarketSessionStatus(
        state=MarketSessionState.UNKNOWN,
        nepal_time=nepal_time,
        reason="Session evaluation not yet implemented",
    )

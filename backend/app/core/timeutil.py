"""Time helpers. Store UTC; reason about the market in Nepal time (UTC+05:45)."""

from __future__ import annotations

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

NEPAL_TZ = ZoneInfo("Asia/Kathmandu")


def utcnow() -> datetime:
    return datetime.now(UTC)


def to_nepal(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        raise ValueError("Naive datetimes are not allowed; attach a timezone first.")
    return ts.astimezone(NEPAL_TZ)


def nepal_now() -> datetime:
    return utcnow().astimezone(NEPAL_TZ)

"""Market data with mandatory provenance."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import DataState
from app.db.base import Base

PRICE = Numeric(18, 4)


class HistoricalCandle(Base):
    """OHLCV bar. Every row records who supplied it, when, and its data state."""

    __tablename__ = "historical_candles"
    __table_args__ = (
        UniqueConstraint(
            "instrument_id",
            "timeframe",
            "bar_start",
            "source_id",
            name="uq_historical_candles_bar",
        ),
        CheckConstraint("high >= low", name="high_gte_low"),
        CheckConstraint("volume >= 0", name="volume_non_negative"),
        CheckConstraint("data_state <> 'UNAVAILABLE'", name="no_unavailable_rows"),
        Index("ix_historical_candles_lookup", "instrument_id", "timeframe", "bar_start"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"))
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"))
    timeframe: Mapped[str] = mapped_column(String(8))  # 1m, 5m, 1d, 1w
    bar_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    open: Mapped[Decimal] = mapped_column(PRICE)
    high: Mapped[Decimal] = mapped_column(PRICE)
    low: Mapped[Decimal] = mapped_column(PRICE)
    close: Mapped[Decimal] = mapped_column(PRICE)
    volume: Mapped[int] = mapped_column(BigInteger)
    turnover: Mapped[Decimal | None] = mapped_column(Numeric(22, 2))
    adjusted: Mapped[bool] = mapped_column(default=False)  # corporate-action adjusted

    data_state: Mapped[DataState] = mapped_column(Enum(DataState, name="data_state"))
    source_reference: Mapped[str | None] = mapped_column(Text)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

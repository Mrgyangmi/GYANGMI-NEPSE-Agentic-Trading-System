"""Reference data: data sources, sectors, instruments."""

from __future__ import annotations

from sqlalchemy import Boolean, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import AuthorizationStatus
from app.db.base import Base, TimestampMixin


class DataSource(TimestampMixin, Base):
    """A market-data / disclosure provider and our authorization to use it."""

    __tablename__ = "data_sources"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    provider_type: Mapped[str] = mapped_column(String(64))  # official | licensed | broker | public
    priority: Mapped[int] = mapped_column(default=100)
    authorization_status: Mapped[AuthorizationStatus] = mapped_column(
        Enum(AuthorizationStatus, name="authorization_status"),
        default=AuthorizationStatus.PENDING_REVIEW,
    )
    documentation_url: Mapped[str | None] = mapped_column(Text)
    terms_reference: Mapped[str | None] = mapped_column(Text)
    is_production_source: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str | None] = mapped_column(Text)


class Sector(TimestampMixin, Base):
    __tablename__ = "sectors"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(200))

    instruments: Mapped[list[Instrument]] = relationship(back_populates="sector")


class Instrument(TimestampMixin, Base):
    __tablename__ = "instruments"
    __table_args__ = (
        UniqueConstraint("exchange", "symbol", name="uq_instruments_exchange_symbol"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    exchange: Mapped[str] = mapped_column(String(16), default="NEPSE")
    symbol: Mapped[str] = mapped_column(String(32), index=True)
    name: Mapped[str] = mapped_column(String(300))
    instrument_type: Mapped[str] = mapped_column(String(32))  # equity | mutual_fund | debenture...
    sector_id: Mapped[int | None] = mapped_column(ForeignKey("sectors.id"), index=True)
    is_suspended: Mapped[bool] = mapped_column(Boolean, default=False)
    is_delisted: Mapped[bool] = mapped_column(Boolean, default=False)
    source_id: Mapped[int | None] = mapped_column(ForeignKey("data_sources.id"))

    sector: Mapped[Sector | None] = relationship(back_populates="instruments")

"""Market-data provider abstraction.

Every concrete provider returns data wrapped in a ``ProvenancedRecord`` so that downstream
consumers (agents, dashboard, backtester) can never lose track of where a number came from
or how fresh it is.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime

from pydantic import BaseModel, model_validator

from app.core.enums import AuthorizationStatus, ConnectionStatus, DataState, MarketDataType


class ProvenancedRecord[T](BaseModel):
    provider: str
    symbol: str | None
    exchange: str = "NEPSE"
    data_type: MarketDataType
    data_state: DataState
    as_of: datetime | None  # timestamp of the data itself (exchange time)
    fetched_at: datetime  # when we retrieved it
    freshness_seconds: float | None
    source_reference: str | None
    connection_status: ConnectionStatus
    payload: T | None
    message: str | None = None

    @model_validator(mode="after")
    def _consistency(self) -> ProvenancedRecord[T]:
        if self.data_state is DataState.UNAVAILABLE and self.payload is not None:
            raise ValueError("UNAVAILABLE records must not carry a payload")
        if self.data_state is not DataState.UNAVAILABLE and self.payload is None:
            raise ValueError("Records with data must carry a payload; use UNAVAILABLE instead")
        if self.data_state is not DataState.UNAVAILABLE and self.as_of is None:
            raise ValueError("Records with data must state their as_of timestamp")
        for ts in (self.as_of, self.fetched_at):
            if ts is not None and ts.tzinfo is None:
                raise ValueError("Timestamps must be timezone-aware")
        return self


class ProviderStatus(BaseModel):
    code: str
    name: str
    provider_type: str
    authorization: AuthorizationStatus
    connection: ConnectionStatus
    capabilities: list[MarketDataType]
    last_success_at: datetime | None = None
    last_error: str | None = None
    setup_instructions: str | None = None


class OHLCVBar(BaseModel):
    bar_start: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    turnover: float | None = None


class Quote(BaseModel):
    last_price: float
    change: float | None = None
    change_pct: float | None = None
    open: float | None = None
    high: float | None = None
    low: float | None = None
    previous_close: float | None = None
    volume: int | None = None
    turnover: float | None = None


class MarketDataProvider(ABC):
    """Interface all market data providers implement."""

    code: str
    name: str
    provider_type: str

    @abstractmethod
    async def status(self) -> ProviderStatus: ...

    @abstractmethod
    async def get_quote(self, symbol: str) -> ProvenancedRecord[Quote]: ...

    @abstractmethod
    async def get_ohlcv(
        self, symbol: str, timeframe: str, start: date, end: date
    ) -> ProvenancedRecord[list[OHLCVBar]]: ...

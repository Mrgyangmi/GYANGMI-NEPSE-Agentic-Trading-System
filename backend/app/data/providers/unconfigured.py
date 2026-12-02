"""Placeholder for a provider we have not yet been authorized/configured to use.

It always answers UNAVAILABLE, with setup instructions. It never returns synthetic data.
"""

from __future__ import annotations

from datetime import date

from app.core.enums import AuthorizationStatus, ConnectionStatus, DataState, MarketDataType
from app.core.timeutil import utcnow
from app.data.providers.base import (
    MarketDataProvider,
    OHLCVBar,
    ProvenancedRecord,
    ProviderStatus,
    Quote,
)


class UnconfiguredProvider(MarketDataProvider):
    def __init__(
        self,
        code: str,
        name: str,
        provider_type: str,
        setup_instructions: str,
        authorization: AuthorizationStatus = AuthorizationStatus.PENDING_REVIEW,
    ) -> None:
        self.code = code
        self.name = name
        self.provider_type = provider_type
        self._setup = setup_instructions
        self._authorization = authorization

    async def status(self) -> ProviderStatus:
        return ProviderStatus(
            code=self.code,
            name=self.name,
            provider_type=self.provider_type,
            authorization=self._authorization,
            connection=ConnectionStatus.NOT_CONFIGURED,
            capabilities=[],
            setup_instructions=self._setup,
        )

    def _unavailable(
        self, symbol: str | None, data_type: MarketDataType
    ) -> ProvenancedRecord[None]:
        return ProvenancedRecord[None](
            provider=self.code,
            symbol=symbol,
            data_type=data_type,
            data_state=DataState.UNAVAILABLE,
            as_of=None,
            fetched_at=utcnow(),
            freshness_seconds=None,
            source_reference=None,
            connection_status=ConnectionStatus.NOT_CONFIGURED,
            payload=None,
            message=f"{self.name} is not configured. {self._setup}",
        )

    async def get_quote(self, symbol: str) -> ProvenancedRecord[Quote]:
        rec = self._unavailable(symbol, MarketDataType.QUOTE)
        return ProvenancedRecord[Quote].model_validate(rec.model_dump())

    async def get_ohlcv(
        self, symbol: str, timeframe: str, start: date, end: date
    ) -> ProvenancedRecord[list[OHLCVBar]]:
        rec = self._unavailable(symbol, MarketDataType.OHLCV)
        return ProvenancedRecord[list[OHLCVBar]].model_validate(rec.model_dump())

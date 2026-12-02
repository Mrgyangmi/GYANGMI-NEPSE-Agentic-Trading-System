"""Application-scoped dependencies held on app.state."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request

from app.brokers.base import BrokerAdapter
from app.core.config import Settings
from app.data.providers.base import MarketDataProvider
from app.market.rules import MarketRules


@dataclass
class AppContext:
    settings: Settings
    providers: list[MarketDataProvider]
    broker: BrokerAdapter
    market_rules: MarketRules


def get_ctx(request: Request) -> AppContext:
    ctx: AppContext = request.app.state.ctx
    return ctx

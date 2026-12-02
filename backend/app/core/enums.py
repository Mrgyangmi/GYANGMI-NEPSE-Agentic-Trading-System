"""Shared enumerations used across the system and persisted in the database."""

from __future__ import annotations

from enum import StrEnum


class DataState(StrEnum):
    """Freshness/provenance state that must accompany every market data record."""

    REAL_TIME = "REAL_TIME"
    DELAYED = "DELAYED"
    HISTORICAL = "HISTORICAL"
    CACHED = "CACHED"
    SIMULATED = "SIMULATED"
    UNAVAILABLE = "UNAVAILABLE"


class ConnectionStatus(StrEnum):
    CONNECTED = "CONNECTED"
    DEGRADED = "DEGRADED"
    DISCONNECTED = "DISCONNECTED"
    NOT_CONFIGURED = "NOT_CONFIGURED"


class AuthorizationStatus(StrEnum):
    """Whether we hold documented permission to use a data source / broker API."""

    AUTHORIZED = "AUTHORIZED"
    PENDING_REVIEW = "PENDING_REVIEW"
    NOT_AUTHORIZED = "NOT_AUTHORIZED"


class AgentMode(StrEnum):
    DISABLED = "DISABLED"
    RESEARCH_ONLY = "RESEARCH_ONLY"  # analysis only, never emits tradeable signals
    LIMITED = "LIMITED"  # prerequisites (data/liquidity/access) not met
    SIGNAL_ONLY = "SIGNAL_ONLY"  # emits signals; paper trading at most
    PAPER = "PAPER"
    LIVE = "LIVE"  # requires LIVE_TRADING_ENABLED + authorized broker + risk engine


class AgentKind(StrEnum):
    SCALPING = "SCALPING"
    DAY_TRADING = "DAY_TRADING"
    BTST = "BTST"  # buy today, sell tomorrow (next trading session)
    SWING_MOMENTUM = "SWING_MOMENTUM"
    POSITION = "POSITION"
    NEWS_EVENT = "NEWS_EVENT"
    ARBITRAGE = "ARBITRAGE"
    ALGORITHMIC = "ALGORITHMIC"


class MarketDataType(StrEnum):
    QUOTE = "QUOTE"
    OHLCV = "OHLCV"
    MARKET_SUMMARY = "MARKET_SUMMARY"
    INDEX = "INDEX"
    FLOORSHEET = "FLOORSHEET"
    MARKET_DEPTH = "MARKET_DEPTH"
    FUNDAMENTALS = "FUNDAMENTALS"
    ANNOUNCEMENT = "ANNOUNCEMENT"
    CORPORATE_ACTION = "CORPORATE_ACTION"
    TRADING_CALENDAR = "TRADING_CALENDAR"

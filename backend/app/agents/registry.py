"""Static definitions of the eight independent agents and their default operating modes.

Strategy logic is implemented in later phases. Modes here reflect current prerequisites:
no agent is allowed beyond SIGNAL_ONLY while no real data provider is connected.
"""

from __future__ import annotations

from pydantic import BaseModel

from app.core.enums import AgentKind, AgentMode


class AgentDefinition(BaseModel):
    number: int
    kind: AgentKind
    name: str
    purpose: str
    timeframes: list[str]
    default_mode: AgentMode
    mode_reason: str
    prerequisites: list[str]
    holds_overnight: bool


AGENTS: tuple[AgentDefinition, ...] = (
    AgentDefinition(
        number=1,
        kind=AgentKind.SCALPING,
        name="Scalping",
        purpose="Short-term intraday price movements.",
        timeframes=["1m", "5m"],
        default_mode=AgentMode.LIMITED,
        mode_reason=(
            "NEPSE tick/1-minute data, sufficient liquidity and low-latency authorized "
            "execution are not confirmed. High-frequency assumptions are not allowed."
        ),
        prerequisites=["verified intraday data source", "authorized broker API", "fee schedule"],
        holds_overnight=False,
    ),
    AgentDefinition(
        number=2,
        kind=AgentKind.DAY_TRADING,
        name="Day Trading",
        purpose="Opportunities within a single trading session.",
        timeframes=["5m", "15m"],
        default_mode=AgentMode.SIGNAL_ONLY,
        mode_reason="Requires verified intraday data and session times.",
        prerequisites=["verified intraday data source", "verified trading sessions"],
        holds_overnight=False,
    ),
    AgentDefinition(
        number=3,
        kind=AgentKind.BTST,
        name="Buy Today, Sell Tomorrow",
        purpose="Short holds across consecutive trading sessions.",
        timeframes=["1d"],
        default_mode=AgentMode.SIGNAL_ONLY,
        mode_reason="Requires the official trading calendar and verified settlement rules.",
        prerequisites=["verified holidays", "verified settlement cycle", "daily OHLCV"],
        holds_overnight=True,
    ),
    AgentDefinition(
        number=4,
        kind=AgentKind.SWING_MOMENTUM,
        name="Swing / Momentum",
        purpose="Moves lasting several days or weeks.",
        timeframes=["1d", "1w"],
        default_mode=AgentMode.SIGNAL_ONLY,
        mode_reason="Requires verified daily OHLCV history.",
        prerequisites=["daily OHLCV", "corporate-action adjustments"],
        holds_overnight=True,
    ),
    AgentDefinition(
        number=5,
        kind=AgentKind.POSITION,
        name="Position Trading",
        purpose="Medium- to long-term fundamentally driven positions.",
        timeframes=["1d", "1w"],
        default_mode=AgentMode.SIGNAL_ONLY,
        mode_reason="Requires verified financial statements from official company reports.",
        prerequisites=["official financial statements", "sector classification"],
        holds_overnight=True,
    ),
    AgentDefinition(
        number=6,
        kind=AgentKind.NEWS_EVENT,
        name="News, Event & Policy",
        purpose="Impact of NEPSE/SEBON/NRB/company events on listed securities.",
        timeframes=["event"],
        default_mode=AgentMode.SIGNAL_ONLY,
        mode_reason=(
            "Every signal must carry a verified source and publication timestamp; "
            "never trades on an LLM opinion alone."
        ),
        prerequisites=["official announcement feeds", "source verification"],
        holds_overnight=True,
    ),
    AgentDefinition(
        number=7,
        kind=AgentKind.ARBITRAGE,
        name="Arbitrage",
        purpose="Genuine, legally executable pricing inefficiencies.",
        timeframes=["event"],
        default_mode=AgentMode.RESEARCH_ONLY,
        mode_reason=(
            "No legitimate, executable arbitrage mechanism within NEPSE has been verified "
            "(single exchange; no confirmed cross-venue or derivatives route). Ordinary "
            "price movements are not arbitrage."
        ),
        prerequisites=["verified executable mechanism", "full cost and settlement model"],
        holds_overnight=True,
    ),
    AgentDefinition(
        number=8,
        kind=AgentKind.ALGORITHMIC,
        name="Algorithmic",
        purpose="Configurable rule/indicator/custom-Python strategy environment.",
        timeframes=["1d", "1w", "intraday-if-available"],
        default_mode=AgentMode.SIGNAL_ONLY,
        mode_reason="Strategies must pass walk-forward and out-of-sample validation first.",
        prerequisites=["historical OHLCV", "backtesting engine"],
        holds_overnight=True,
    ),
)


def effective_mode(agent: AgentDefinition, live_trading_enabled: bool) -> AgentMode:
    """Clamp an agent's mode by global safety switches."""
    if agent.default_mode is AgentMode.LIVE and not live_trading_enabled:
        return AgentMode.PAPER
    return agent.default_mode

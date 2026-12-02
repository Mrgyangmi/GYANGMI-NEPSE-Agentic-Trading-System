from __future__ import annotations

from app.agents.registry import AGENTS, effective_mode
from app.core.enums import AgentKind, AgentMode


def test_eight_independent_agents() -> None:
    assert len(AGENTS) == 8
    assert sorted(a.number for a in AGENTS) == list(range(1, 9))
    assert {a.kind for a in AGENTS} == set(AgentKind)


def test_conservative_default_modes() -> None:
    modes = {a.kind: a.default_mode for a in AGENTS}
    assert modes[AgentKind.ARBITRAGE] is AgentMode.RESEARCH_ONLY
    assert modes[AgentKind.SCALPING] is AgentMode.LIMITED
    assert all(m not in (AgentMode.LIVE, AgentMode.PAPER) for m in modes.values())


def test_day_traders_do_not_hold_overnight() -> None:
    by_kind = {a.kind: a for a in AGENTS}
    assert not by_kind[AgentKind.DAY_TRADING].holds_overnight
    assert not by_kind[AgentKind.SCALPING].holds_overnight


def test_live_mode_clamped_without_global_flag() -> None:
    live = AGENTS[3].model_copy(update={"default_mode": AgentMode.LIVE})
    assert effective_mode(live, live_trading_enabled=False) is AgentMode.PAPER

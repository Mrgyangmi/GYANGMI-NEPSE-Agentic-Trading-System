from __future__ import annotations

from datetime import UTC, datetime

from app.core.config import Settings
from app.market.rules import MarketRule, MarketRules, load_market_rules
from app.market.session import MarketSessionState, market_session_status


def test_shipped_rules_are_all_unverified() -> None:
    rules = load_market_rules(Settings().market_rules_path)
    assert rules.exchange == "NEPSE"
    assert rules.timezone == "Asia/Kathmandu"
    assert rules.rules, "rules file should list the expected rule keys"
    assert rules.unverified() == sorted(rules.rules)
    assert rules.get("brokerage_commission") is None


def test_rule_needs_value_source_and_verification() -> None:
    assert not MarketRule(value=1, verified=True, source=None).usable
    assert not MarketRule(value=1, verified=False, source="notice").usable
    assert not MarketRule(value=None, verified=True, source="notice").usable
    assert MarketRule(value=1, verified=True, source="notice").usable


def test_session_unknown_when_rules_unverified() -> None:
    rules = MarketRules(exchange="NEPSE", timezone="Asia/Kathmandu", rules={})
    st = market_session_status(rules, datetime(2026, 12, 2, 6, 0, tzinfo=UTC))
    assert st.state is MarketSessionState.UNKNOWN
    assert "trading_sessions" in st.reason
    # 06:00 UTC == 11:45 Nepal time (UTC+05:45)
    assert (st.nepal_time.hour, st.nepal_time.minute) == (11, 45)

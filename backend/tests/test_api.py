from __future__ import annotations

from fastapi.testclient import TestClient


def test_liveness(client: TestClient) -> None:
    assert client.get("/api/health").json() == {"status": "ok"}


def test_agents_endpoint(client: TestClient) -> None:
    agents = client.get("/api/agents").json()
    assert len(agents) == 8
    assert all(a["signal"] is None for a in agents)
    assert client.get("/api/agents/7").json()["effective_mode"] == "RESEARCH_ONLY"
    assert client.get("/api/agents/99").status_code == 404


def test_quote_is_unavailable_not_synthetic(client: TestClient) -> None:
    body = client.get("/api/market/quote/nabil").json()
    assert body["symbol"] == "NABIL"
    assert body["data_state"] == "UNAVAILABLE"
    assert body["payload"] is None
    assert body["provider"] == "none"
    assert "No configured, authorized data provider" in body["message"]


def test_quote_rejects_bad_symbol(client: TestClient) -> None:
    assert client.get("/api/market/quote/bad;symbol").status_code == 422


def test_market_status_unknown(client: TestClient) -> None:
    assert client.get("/api/market/status").json()["state"] == "UNKNOWN"


def test_system_health_reports_failures_honestly(client: TestClient) -> None:
    h = client.get("/api/system/health").json()
    comps = {c["name"]: c for c in h["components"]}
    assert comps["database"]["ok"] is False
    assert comps["redis"]["ok"] is False
    assert comps["market_rules"]["ok"] is False
    assert h["live_trading_enabled"] is False
    assert h["any_real_data_source"] is False
    assert h["broker"]["connection"] == "NOT_CONFIGURED"
    assert h["broker"]["capabilities"] == []
    assert all(p["connection"] == "NOT_CONFIGURED" for p in h["data_providers"])

from __future__ import annotations

from app.core.logging import _redact


def test_secrets_are_redacted() -> None:
    out = _redact(None, "info", {"api_key": "abc", "password": "p", "otp": "1", "symbol": "NABIL"})
    assert out["api_key"] == out["password"] == out["otp"] == "***REDACTED***"
    assert out["symbol"] == "NABIL"

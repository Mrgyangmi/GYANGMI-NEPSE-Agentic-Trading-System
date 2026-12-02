from __future__ import annotations

from app.core.logging import _redact


def test_secrets_are_redacted() -> None:
    out = _redact(None, "info", {"api_key": "abc", "password": "p", "otp": "1", "symbol": "NABIL"})
    assert out["api_key"] == out["password"] == out["otp"] == "***REDACTED***"
    assert out["symbol"] == "NABIL"


def test_cors_origins_from_plain_env(monkeypatch: object) -> None:
    """Regression: a plain CORS_ORIGINS value in .env crashed startup."""
    import pytest

    from app.core.config import Settings

    mp: pytest.MonkeyPatch = monkeypatch  # type: ignore[assignment]
    mp.setenv("CORS_ORIGINS", "http://localhost:5173, http://127.0.0.1:5173")
    assert Settings().cors_origins == ["http://localhost:5173", "http://127.0.0.1:5173"]
    mp.setenv("CORS_ORIGINS", "http://localhost:5173")
    assert Settings().cors_origins == ["http://localhost:5173"]

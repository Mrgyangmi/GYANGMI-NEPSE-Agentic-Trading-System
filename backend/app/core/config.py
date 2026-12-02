"""Application settings, loaded from environment variables / .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

_REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"

    database_url: str = "mysql+aiomysql://gyangmi:gyangmi@localhost:3306/gyangmi?charset=utf8mb4"
    redis_url: str = "redis://localhost:6379/0"

    # Hard safety switch. Even when true, orders still require the risk engine and an
    # authorized broker adapter; no such adapter exists yet.
    live_trading_enabled: bool = False

    market_rules_path: Path = _REPO_ROOT / "config" / "market_rules.json"

    sharehub_api_key: SecretStr | None = None
    sharehub_api_base_url: str | None = None

    # NoDecode: accept a plain comma-separated env value (not only JSON).
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:5173"]
    )

    @property
    def sync_database_url(self) -> str:
        """Synchronous (PyMySQL) URL used by Alembic migrations."""
        return self.database_url.replace("+aiomysql", "+pymysql", 1)

    @field_validator("database_url")
    @classmethod
    def _require_mysql(cls, v: str) -> str:
        if not v.startswith("mysql+aiomysql://"):
            raise ValueError("DATABASE_URL must use the mysql+aiomysql:// driver")
        return v

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, v: object) -> object:
        if isinstance(v, str):
            return [o.strip() for o in v.split(",") if o.strip()]
        return v

    @field_validator("sharehub_api_key", mode="before")
    @classmethod
    def _blank_is_none(cls, v: object) -> object:
        return None if v == "" else v


@lru_cache
def get_settings() -> Settings:
    return Settings()

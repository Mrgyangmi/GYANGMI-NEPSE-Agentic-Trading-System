"""FastAPI application entry point."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.deps import AppContext
from app.api.routes import agents, market, system
from app.brokers.base import NoLiveBroker
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging, get_logger
from app.data.providers.registry import build_providers
from app.market.rules import load_market_rules


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    log = get_logger("app")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        rules = load_market_rules(settings.market_rules_path)
        app.state.ctx = AppContext(
            settings=settings,
            providers=build_providers(settings),
            broker=NoLiveBroker(),
            market_rules=rules,
        )
        log.info(
            "startup",
            env=settings.app_env,
            live_trading_enabled=settings.live_trading_enabled,
            unverified_rules=rules.unverified(),
        )
        if settings.live_trading_enabled:
            log.warning("live_trading_flag_set_but_no_authorized_broker_adapter")
        yield
        log.info("shutdown")

    app = FastAPI(title="GYANGMI NEPSE Agentic Trading System", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    for r in (system.router, agents.router, market.router):
        app.include_router(r, prefix="/api")
    return app


app = create_app()

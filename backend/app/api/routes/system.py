"""Health and system status."""

from __future__ import annotations

import asyncio
from datetime import datetime
from urllib.parse import urlparse

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import AppContext, get_ctx
from app.brokers.base import BrokerStatus
from app.core.timeutil import utcnow
from app.data.providers.base import ProviderStatus
from app.db.session import ping_database

router = APIRouter(tags=["system"])


class ComponentHealth(BaseModel):
    name: str
    ok: bool
    detail: str | None = None


class SystemHealth(BaseModel):
    checked_at: datetime
    environment: str
    live_trading_enabled: bool
    components: list[ComponentHealth]
    data_providers: list[ProviderStatus]
    broker: BrokerStatus
    any_real_data_source: bool


async def _ping_redis(url: str, timeout_s: float = 2.0) -> tuple[bool, str | None]:
    parsed = urlparse(url)
    try:
        async with asyncio.timeout(timeout_s):
            reader, writer = await asyncio.open_connection(
                parsed.hostname or "localhost", parsed.port or 6379
            )
            writer.write(b"PING\r\n")
            await writer.drain()
            resp = await reader.readline()
            writer.close()
            await writer.wait_closed()
        if resp.startswith(b"+PONG"):
            return True, None
        return False, "unexpected response"
    except Exception as exc:  # noqa: BLE001 - health check must not raise
        return False, type(exc).__name__


@router.get("/health")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/system/health", response_model=SystemHealth)
async def system_health(ctx: AppContext = Depends(get_ctx)) -> SystemHealth:  # noqa: B008
    (db_ok, db_err), (redis_ok, redis_err) = await asyncio.gather(
        ping_database(ctx.settings.database_url), _ping_redis(ctx.settings.redis_url)
    )
    providers = [await p.status() for p in ctx.providers]
    return SystemHealth(
        checked_at=utcnow(),
        environment=ctx.settings.app_env,
        live_trading_enabled=ctx.settings.live_trading_enabled,
        components=[
            ComponentHealth(name="database", ok=db_ok, detail=db_err),
            ComponentHealth(name="redis", ok=redis_ok, detail=redis_err),
            ComponentHealth(
                name="market_rules",
                ok=not ctx.market_rules.unverified(),
                detail=f"{len(ctx.market_rules.unverified())} unverified rule(s)",
            ),
        ],
        data_providers=providers,
        broker=await ctx.broker.status(),
        any_real_data_source=any(p.connection == "CONNECTED" for p in providers),
    )

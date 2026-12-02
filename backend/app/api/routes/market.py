from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import AppContext, get_ctx
from app.core.enums import DataState
from app.core.timeutil import utcnow
from app.data.providers.base import ProvenancedRecord, Quote
from app.market.rules import MarketRules
from app.market.session import MarketSessionStatus, market_session_status

router = APIRouter(prefix="/market", tags=["market"])

_SYMBOL_RE = re.compile(r"^[A-Z0-9]{1,20}$")


@router.get("/status", response_model=MarketSessionStatus)
async def status(ctx: AppContext = Depends(get_ctx)) -> MarketSessionStatus:  # noqa: B008
    return market_session_status(ctx.market_rules, utcnow())


@router.get("/rules", response_model=MarketRules)
async def rules(ctx: AppContext = Depends(get_ctx)) -> MarketRules:  # noqa: B008
    return ctx.market_rules


@router.get("/quote/{symbol}", response_model=ProvenancedRecord[Quote])
async def quote(symbol: str, ctx: AppContext = Depends(get_ctx)) -> Any:  # noqa: B008
    """Ask providers in priority order. If none has data, return UNAVAILABLE — never synthetic."""
    symbol = symbol.upper()
    if not _SYMBOL_RE.match(symbol):
        raise HTTPException(status_code=422, detail="Invalid symbol")
    last: ProvenancedRecord[Quote] | None = None
    for provider in ctx.providers:
        rec = await provider.get_quote(symbol)
        if rec.data_state is not DataState.UNAVAILABLE:
            return rec
        last = rec
    if last is None:
        raise HTTPException(status_code=503, detail="No data providers registered")
    tried = ", ".join(p.code for p in ctx.providers)
    return last.model_copy(
        update={
            "provider": "none",
            "message": "No configured, authorized data provider can supply this quote. "
            f"Tried: {tried}.",
        }
    )

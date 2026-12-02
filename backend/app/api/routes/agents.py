from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.agents.registry import AGENTS, AgentDefinition, effective_mode
from app.api.deps import AppContext, get_ctx
from app.core.enums import AgentMode

router = APIRouter(prefix="/agents", tags=["agents"])


class AgentView(AgentDefinition):
    effective_mode: AgentMode
    signal: None = None  # no signals until strategies + real data exist
    open_positions: int = 0


def _view(a: AgentDefinition, ctx: AppContext) -> AgentView:
    return AgentView(
        **a.model_dump(),
        effective_mode=effective_mode(a, ctx.settings.live_trading_enabled),
    )


@router.get("", response_model=list[AgentView])
async def list_agents(ctx: AppContext = Depends(get_ctx)) -> list[AgentView]:  # noqa: B008
    return [_view(a, ctx) for a in AGENTS]


@router.get("/{number}", response_model=AgentView)
async def get_agent(number: int, ctx: AppContext = Depends(get_ctx)) -> AgentView:  # noqa: B008
    for a in AGENTS:
        if a.number == number:
            return _view(a, ctx)
    raise HTTPException(status_code=404, detail="Agent not found")

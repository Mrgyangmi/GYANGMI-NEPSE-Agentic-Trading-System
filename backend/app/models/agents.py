"""Trading agents and their versioned configurations."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import AgentKind, AgentMode
from app.db.base import Base, TimestampMixin


class TradingAgent(TimestampMixin, Base):
    __tablename__ = "trading_agents"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[AgentKind] = mapped_column(Enum(AgentKind, name="agent_kind"), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    mode: Mapped[AgentMode] = mapped_column(Enum(AgentMode, name="agent_mode"))
    mode_reason: Mapped[str | None] = mapped_column(Text)


class AgentConfiguration(Base):
    """Immutable, versioned configuration; a new row per change."""

    __tablename__ = "agent_configurations"
    __table_args__ = (UniqueConstraint("agent_id", "version", name="uq_agent_config_version"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    agent_id: Mapped[int] = mapped_column(ForeignKey("trading_agents.id"), index=True)
    version: Mapped[int]
    parameters: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    created_by: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

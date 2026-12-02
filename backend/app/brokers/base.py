"""Broker adapter abstraction.

No broker adapter is implemented. Adapters are added only when a broker publishes an
official API and grants written authorization. The system must never automate TMS
logins, solve CAPTCHAs or handle OTPs on the user's behalf.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import StrEnum

from pydantic import BaseModel

from app.core.enums import AuthorizationStatus, ConnectionStatus


class BrokerCapability(StrEnum):
    ACCOUNT_BALANCE = "ACCOUNT_BALANCE"
    HOLDINGS = "HOLDINGS"
    PLACE_ORDER = "PLACE_ORDER"
    MODIFY_ORDER = "MODIFY_ORDER"
    CANCEL_ORDER = "CANCEL_ORDER"
    ORDER_STATUS = "ORDER_STATUS"
    EXECUTIONS = "EXECUTIONS"
    TRANSACTION_HISTORY = "TRANSACTION_HISTORY"
    MARKET_DATA = "MARKET_DATA"


class BrokerStatus(BaseModel):
    code: str
    name: str
    is_simulated: bool
    authorization: AuthorizationStatus
    connection: ConnectionStatus
    capabilities: list[BrokerCapability]
    notes: str | None = None


class BrokerAdapter(ABC):
    code: str
    name: str
    is_simulated: bool

    @abstractmethod
    async def status(self) -> BrokerStatus: ...


class NoLiveBroker(BrokerAdapter):
    """Reports truthfully that no live broker integration exists."""

    code = "none"
    name = "No live broker connected"
    is_simulated = False

    async def status(self) -> BrokerStatus:
        return BrokerStatus(
            code=self.code,
            name=self.name,
            is_simulated=False,
            authorization=AuthorizationStatus.NOT_AUTHORIZED,
            connection=ConnectionStatus.NOT_CONFIGURED,
            capabilities=[],
            notes=(
                "No NEPSE broker with an official, authorized trading API has been integrated. "
                "Execution is limited to paper trading (planned)."
            ),
        )

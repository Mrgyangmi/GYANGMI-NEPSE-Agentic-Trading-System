"""Loads configurable NEPSE market rules and reports their verification status.

A rule is only usable when it has a value, a source, and ``verified: true``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class MarketRule(BaseModel):
    value: Any = None
    verified: bool = False
    source: str | None = None
    notes: str | None = None

    @property
    def usable(self) -> bool:
        return self.verified and self.value is not None and bool(self.source)


class MarketRules(BaseModel):
    exchange: str
    timezone: str
    rules: dict[str, MarketRule] = Field(default_factory=dict)

    def get(self, key: str) -> MarketRule | None:
        rule = self.rules.get(key)
        return rule if rule and rule.usable else None

    def unverified(self) -> list[str]:
        return sorted(k for k, r in self.rules.items() if not r.usable)


def load_market_rules(path: Path) -> MarketRules:
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw.pop("_comment", None)
    return MarketRules.model_validate(raw)

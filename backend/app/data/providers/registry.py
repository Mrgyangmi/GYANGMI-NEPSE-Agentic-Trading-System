"""Provider registry, in priority order from the project specification.

No provider is wired to a live endpoint in Phase 1. Each entry explains what is needed
before it can be enabled. Adding a real provider means implementing ``MarketDataProvider``
and swapping it in here once documentation and authorization are confirmed.
"""

from __future__ import annotations

from app.core.config import Settings
from app.data.providers.base import MarketDataProvider
from app.data.providers.unconfigured import UnconfiguredProvider


def build_providers(settings: Settings) -> list[MarketDataProvider]:
    sharehub_note = (
        "API key detected, but no adapter is implemented yet; access terms, pricing and "
        "permitted use must be reviewed before enabling."
        if settings.sharehub_api_key
        else "Obtain an API key and written usage terms, then set SHAREHUB_API_KEY and "
        "SHAREHUB_API_BASE_URL in .env."
    )
    return [
        UnconfiguredProvider(
            "nepse_official",
            "NEPSE official data access",
            "official",
            "Confirm whether NEPSE offers documented, permitted programmatic data access "
            "(or a data-vendor licence) and record the agreement in data_sources.",
        ),
        UnconfiguredProvider(
            "licensed_vendor",
            "Licensed NEPSE market-data vendor",
            "licensed",
            "Identify a vendor licensed by NEPSE to redistribute market data and obtain a "
            "contract and API credentials.",
        ),
        UnconfiguredProvider(
            "broker_market_data",
            "Authorized broker market-data API",
            "broker",
            "Requires a broker that publishes an official, documented API and grants access.",
        ),
        UnconfiguredProvider(
            "sharehub",
            "ShareHub Nepal API",
            "public",
            sharehub_note,
        ),
    ]

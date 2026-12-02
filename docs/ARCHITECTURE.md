# GYANGMI NEPSE Agentic Trading System — Architecture

Status: **Phase 1 (Foundation)**. This document describes the target architecture and
marks clearly what exists today versus what is planned.

## Guiding rules (non-negotiable)

1. **No fabricated market data, broker connections, balances, orders or executions.**
   When a source is not configured, the system reports `UNAVAILABLE` — it never falls
   back to synthetic data silently.
2. **Every market record carries provenance**: provider, symbol, exchange, timestamp,
   data type, freshness, source reference, connection status, and a `DataState`
   (`REAL_TIME | DELAYED | HISTORICAL | CACHED | SIMULATED | UNAVAILABLE`).
3. **Deterministic code owns money and risk.** LLMs may classify, explain and
   research; they never place orders or override risk limits.
4. **Live execution is disabled by default** and stays disabled until an official,
   documented, authorized broker API exists and is explicitly enabled.
5. **Market rules are configuration, not code.** Trading hours, holidays, price bands,
   fees, lot sizes and settlement rules live in `config/market_rules.json` with a
   source reference and a `verified` flag. Unverified rules are treated as unknown.

## High-level component map

```
                 ┌──────────────────────────────────────────────┐
                 │        React + TS Trading Terminal (Vite)     │
                 │  dashboards · charts · agent control · health │
                 └──────────────────────┬───────────────────────┘
                                        │ REST + WebSocket
┌───────────────────────────────────────▼──────────────────────────────────────┐
│                               FastAPI backend                                │
│                                                                              │
│  ┌─────────────┐  ┌──────────────────┐  ┌───────────────┐  ┌──────────────┐  │
│  │ Market Data │  │ 8 Strategy Agents │─▶│ Orchestrator  │─▶│ Risk Engine  │  │
│  │   Engine    │─▶│ (independent)     │  │ (rank/explain)│  │ (determin.)  │  │
│  │ provider    │  └──────────────────┘  └───────────────┘  └──────┬───────┘  │
│  │ abstraction │                                                  │          │
│  └─────┬───────┘   ┌──────────────┐   ┌───────────────┐   ┌───────▼───────┐  │
│        │           │ Backtesting  │   │ AI layer (LLM │   │ Execution:    │  │
│        │           │ engine       │   │ abstraction)  │   │ Paper broker  │  │
│        │           └──────────────┘   └───────────────┘   │ | Live (off)  │  │
│        │                                                  └───────────────┘  │
└────────┼─────────────────────────────────────────────────────────────────────┘
         │
  ┌──────▼──────┐   ┌──────────┐   ┌───────────────────────────┐
  │  MySQL 8    │   │  Redis   │   │ Workers (Celery/APScheduler)│
  └─────────────┘   └──────────┘   └───────────────────────────┘
```

## Backend package layout (`backend/app`)

| Package | Responsibility | Phase 1 state |
|---|---|---|
| `core/` | settings, structured logging, enums, Nepal time helpers | implemented |
| `db/` | SQLAlchemy base, async engine/session | implemented |
| `models/` | ORM models | foundation subset (see below) |
| `data/providers/` | `MarketDataProvider` interface, provenance envelope, registry | interface + "unconfigured" provider only |
| `brokers/` | `BrokerAdapter` interface, capability flags | interface only; no adapters |
| `market/` | configurable market rules loader + verification status | implemented, all rules unverified |
| `agents/` | registry of the 8 agents and their operating modes | registry only; strategies in later phases |
| `api/routes/` | health, system status, agents, market rules, data sources | implemented |

Planned packages (later phases): `orchestrator/`, `risk/`, `backtest/`, `paper/`,
`ai/`, `workers/`.

## Database

MySQL 8 (8.0.16 or later) via SQLAlchemy 2.x ORM + Alembic. The async app uses the
`aiomysql` driver, and migrations use `PyMySQL`, which is derived automatically from the
same `DATABASE_URL`. The schema is `utf8mb4` on InnoDB.

**Timestamps.** MySQL has no timezone-aware column type, so every timestamp column uses
the `UTCDateTime` type (`app/db/base.py`):
- It is stored as `DATETIME(6)`, holding naive UTC.
- Writes reject naive Python datetimes, so a local time can never be saved by mistake.
- Reads always return timezone-aware UTC.

Every connection runs `SET time_zone = '+00:00'`, so `CURRENT_TIMESTAMP(6)` defaults are
UTC too. Conversion to `Asia/Kathmandu` (UTC+05:45) happens at the market-logic and
display boundary.

**MySQL-specific notes**
- Enums are inline `ENUM` columns. JSON columns use MySQL `JSON`.
- `CHECK` constraints (for example `high >= low`) are enforced from MySQL 8.0.16.
- DDL is not transactional: a migration that fails partway leaves partial tables, so
  always test migrations up and down before deploying.
- MySQL will not drop an index that backs a foreign key, so downgrades drop whole tables.

Phase 1 migration (`0001_foundation`) creates:

- `data_sources` — registered providers, their authorization status and terms reference
- `sectors`, `instruments` — reference data (empty until a verified source loads them)
- `historical_candles` — OHLCV with full provenance columns
- `trading_agents`, `agent_configurations` — versioned per-agent config
- `audit_logs`, `system_logs`

The remaining tables from the spec (users/roles, companies, financial statements,
corporate actions, announcements, news, strategies, signals, portfolios, holdings,
orders, executions, transactions, backtests, paper accounts, risk limits/events,
broker accounts/connections, market_data) are added in the phase that first needs
them, each with its own migration.

## Agent operating modes

| # | Agent | Default mode | Why |
|---|---|---|---|
| 1 | Scalping | `LIMITED` | Requires verified intraday/tick data, liquidity and execution access that are not yet confirmed for NEPSE |
| 2 | Day Trading | `SIGNAL_ONLY` | Needs intraday data; no live execution |
| 3 | Buy Today, Sell Tomorrow | `SIGNAL_ONLY` | Needs verified trading calendar + settlement rules |
| 4 | Swing / Momentum | `SIGNAL_ONLY` | Daily OHLCV |
| 5 | Position | `SIGNAL_ONLY` | Needs verified fundamentals |
| 6 | News / Event / Policy | `SIGNAL_ONLY` | Every signal must carry source + timestamp |
| 7 | Arbitrage | `RESEARCH_ONLY` | No verified legally executable arbitrage mechanism within NEPSE |
| 8 | Algorithmic | `SIGNAL_ONLY` | Strategy dev environment; execution gated by risk engine |

No agent can reach `LIVE` while `LIVE_TRADING_ENABLED=false` (the default), and even
then only through the risk engine and an authorized broker adapter.

## Data provider evaluation order

1. NEPSE official, documented data access
2. Licensed NEPSE market-data vendors
3. Authorized broker market-data APIs
4. Official company disclosures / annual reports
5. SEBON · 6. NRB · 7. CDSC publications
8. Other reliable public sources where permitted (e.g. ShareHub Nepal API — pending
   review of documentation, pricing, authorization and permitted use)

Scraping or undocumented endpoints are never the production source of truth.

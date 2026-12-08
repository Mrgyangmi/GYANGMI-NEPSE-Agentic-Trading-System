# GYANGMI — NEPSE Agentic Trading System

A modular trading platform for the Nepal Stock Exchange: eight independent strategy agents,
a central orchestrator, a deterministic risk engine, backtesting, paper trading and a
professional dashboard.

**Live site:** https://gyangmi-nepse.onrender.com (free hosting: the first visit after a quiet
period can take about 50 seconds)

> **Current status: Phase 1 (Foundation).** No market data provider or broker is connected
> yet, so the system shows every market and portfolio figure as `UNAVAILABLE`. That is
> intentional: the system never fabricates prices, balances or connections.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the design.

## What exists now

- **Backend** (FastAPI, SQLAlchemy 2, Alembic, MySQL 8, structlog)
  - Data-provider abstraction with a mandatory provenance envelope (`ProvenancedRecord`)
    that enforces data state, timestamps and source. Payloads cannot be marked `UNAVAILABLE`,
    and records that carry data must state their `as_of` time.
  - Provider registry in the spec's priority order; every provider reports
    `NOT_CONFIGURED` plus setup instructions.
  - Broker abstraction; the only adapter truthfully reports "no live broker connected".
  - Registry of the 8 agents with conservative default modes (Scalping `LIMITED`,
    Arbitrage `RESEARCH_ONLY`, the others `SIGNAL_ONLY`). `LIVE` is impossible while
    `LIVE_TRADING_ENABLED=false`.
  - Market rules live in `config/market_rules.json`. All of them are **unverified**, so
    market status reports `UNKNOWN` instead of guessing.
  - Migration `0001_foundation`: data_sources, sectors, instruments, historical_candles
    (with provenance columns and DB-level checks), trading_agents, agent_configurations,
    audit_logs, system_logs. It seeds the 8 agents and the candidate data sources, all
    `PENDING_REVIEW` and none marked as a production source. No market data is seeded.
  - API: `/api/health`, `/api/system/health`, `/api/agents`, `/api/agents/{n}`,
    `/api/market/status`, `/api/market/rules`, `/api/market/quote/{symbol}`.
- **Frontend** (React 19, TypeScript, Vite, Tailwind v4): dark terminal shell with the
  Dashboard, Agent Control and System Health views, plus a data-state badge on every figure.
  Sections that are not built yet are clearly marked as such.

## Run locally

```bash
cp .env.example .env          # set MYSQL_PASSWORD, MYSQL_ROOT_PASSWORD and DATABASE_URL
docker compose up --build     # mysql, redis, backend (runs migrations), frontend
# API:      http://localhost:8000/docs
# Terminal: http://localhost:5173
# From your Mac, MySQL is on port 3307 and Redis on 6380 (so they don't clash with
# a MySQL/Redis you may already run locally on 3306/6379).
```

### Run in GitHub Codespaces

1. On the repo page: **Code → Codespaces → Create codespace on main**.
2. Wait for setup. The Codespace creates `.env` with random passwords (`.devcontainer/setup-env.sh`)
   and runs `docker compose up -d --build` on every start. The first start takes a few minutes.
3. Open the **Ports** tab and open port **5173 (Dashboard)**.

The dashboard calls the backend through its own `/api` proxy, so it works on the Codespaces URL
(`*.app.github.dev`) without opening port 8000 to the browser. Stop the Codespace when you are
done, because running Codespaces use your monthly quota.

Without Docker (MySQL 8.0.16+ required, because older versions ignore CHECK constraints):

```bash
# in MySQL: CREATE DATABASE gyangmi CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
cd backend && pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
cd ../frontend && npm install && npm run dev
```

### Deploy as one web service (Render + TiDB Cloud / hosted MySQL)

The root `Dockerfile` builds the dashboard and serves it from the backend on one URL. On
start it creates the database if needed, runs migrations, then listens on `$PORT`.
Set these environment variables instead of `DATABASE_URL`:

| Variable | Example |
|---|---|
| `DB_HOST` | `gateway01.ap-southeast-1.prod.aws.tidbcloud.com` |
| `DB_PORT` | `4000` |
| `DB_USER` | `xxxxxxxx.root` |
| `DB_PASSWORD` | your database password |
| `DB_NAME` | `gyangmi_nepse` |
| `DB_SSL` | `true` |
| `REDIS_URL` | optional; health shows Redis as down without it |

## Checks

```bash
cd backend
pytest                       # unit tests (no network, no market data)
pytest -m integration        # needs DATABASE_URL pointing at a migrated real MySQL 8
ruff check . && ruff format --check . && mypy app
cd ../frontend && npm run build
```

## Before Phase 2 (decisions and inputs needed from you)

1. **Market data source.** Which provider can you get authorized access to (NEPSE data
   licence, licensed vendor, broker API, or ShareHub API key and terms)? Until one is
   configured, charts, agents and backtests have nothing real to run on.
2. **Market rules.** Fill in `config/market_rules.json` from the official NEPSE/SEBON/CDSC
   notices (sessions, holidays, price bands, fees, CGT, settlement), each with its source.
   A human sets `verified: true` after review.
3. **Broker.** Find out whether your broker offers an official API. If none does, execution
   stays paper-only.

## Roadmap

| Phase | Scope |
|---|---|
| 1 ✅ | Foundation: structure, backend, frontend, DB, migrations, health, provenance |
| 2 | First real data provider, instruments/sectors load, OHLCV ingestion, verified calendar, charts |
| 3 | Indicators, agents 4/5/8 on daily data, backtesting engine, announcements feed |
| 4 | Risk engine, orchestrator, paper trading, auth/RBAC |
| 5 | Intraday agents (if data allows), news NLP, broker adapter (if authorized) |

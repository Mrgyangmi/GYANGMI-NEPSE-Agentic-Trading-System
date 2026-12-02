import { useState } from "react";
import { api, type QuoteRecord } from "../api/client";
import { useApi } from "../api/useApi";
import { ConnBadge, DataStateBadge, ErrorBox, Panel, Unavailable } from "../components/ui";

const PORTFOLIO_METRICS = [
  "Total portfolio value",
  "Available cash",
  "Invested amount",
  "Daily P/L",
  "Overall P/L",
  "Open positions",
];

const MARKET_METRICS = [
  "NEPSE Index",
  "Sensitive Index",
  "Float Index",
  "Turnover",
  "Traded shares",
  "Transactions",
];

function QuoteLookup() {
  const [symbol, setSymbol] = useState("");
  const [rec, setRec] = useState<QuoteRecord | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const lookup = async () => {
    if (!symbol.trim()) return;
    setErr(null);
    setRec(null);
    try {
      setRec(await api.quote(symbol.trim()));
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    }
  };

  return (
    <div className="space-y-3">
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          void lookup();
        }}
      >
        <input
          value={symbol}
          onChange={(e) => setSymbol(e.target.value.toUpperCase())}
          placeholder="Symbol, e.g. NABIL"
          className="w-48 rounded border border-white/10 bg-black/30 px-2 py-1.5 font-mono text-sm outline-none focus:border-teal-500/60"
        />
        <button className="rounded bg-teal-600/80 px-3 py-1.5 text-sm font-medium hover:bg-teal-600">Get quote</button>
      </form>
      {err && <ErrorBox error={err} />}
      {rec && (
        <div className="rounded border border-white/[0.06] bg-black/20 p-3 text-sm">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <span className="font-mono font-semibold">{rec.symbol}</span>
            <DataStateBadge state={rec.data_state} />
            <ConnBadge status={rec.connection_status} />
            <span className="text-xs text-slate-500">provider: {rec.provider}</span>
          </div>
          {rec.payload ? (
            <div className="font-mono text-2xl">{rec.payload.last_price.toFixed(2)}</div>
          ) : (
            <p className="text-xs text-slate-400">{rec.message}</p>
          )}
          <div className="mt-2 text-[11px] text-slate-500">
            as of: {rec.as_of ?? "—"} · fetched: {new Date(rec.fetched_at).toISOString()}
          </div>
        </div>
      )}
    </div>
  );
}

export function Dashboard() {
  const health = useApi(api.health, 30_000);
  const noData = health.data && !health.data.any_real_data_source;
  const reason = noData ? "No authorized market data provider is connected." : null;

  return (
    <div className="space-y-4">
      {health.error && <ErrorBox error={health.error} onRetry={health.reload} />}
      {noData && (
        <div className="rounded border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-200">
          <strong>No real market data connected.</strong> Every figure below is shown as UNAVAILABLE rather than
          estimated. Configure an authorized provider (see System Health) to populate this dashboard.
        </div>
      )}

      <Panel title="Portfolio" right={<span className="text-[11px] text-slate-500">Paper trading — Phase 4</span>}>
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-6">
          {PORTFOLIO_METRICS.map((m) => (
            <Unavailable key={m} label={m} />
          ))}
        </div>
        <p className="mt-3 text-[11px] text-slate-500">
          No paper or live account exists yet. Balances are never displayed until a real account backs them.
        </p>
      </Panel>

      <Panel title="NEPSE market overview">
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-6">
          {MARKET_METRICS.map((m) => (
            <Unavailable key={m} label={m} />
          ))}
        </div>
        {reason && <p className="mt-3 text-[11px] text-slate-500">{reason}</p>}
      </Panel>

      <Panel title="Quote lookup (provenance check)">
        <QuoteLookup />
      </Panel>
    </div>
  );
}

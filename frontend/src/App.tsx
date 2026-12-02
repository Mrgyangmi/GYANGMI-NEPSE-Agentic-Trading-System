import { useEffect, useState } from "react";
import { api } from "./api/client";
import { useApi } from "./api/useApi";
import { Agents } from "./views/Agents";
import { Dashboard } from "./views/Dashboard";
import { SystemHealth } from "./views/SystemHealth";

type ViewKey =
  | "dashboard"
  | "stock"
  | "agents"
  | "portfolio"
  | "news"
  | "backtest"
  | "risk"
  | "health";

const NAV: { key: ViewKey; label: string; planned?: string }[] = [
  { key: "dashboard", label: "Dashboard" },
  { key: "stock", label: "Stocks & Charts", planned: "Phase 2 — needs a real OHLCV provider" },
  { key: "agents", label: "Agent Control" },
  { key: "portfolio", label: "Portfolio", planned: "Phase 4 — paper trading" },
  { key: "news", label: "News & Events", planned: "Phase 3 — official announcement feeds" },
  { key: "backtest", label: "Backtesting", planned: "Phase 3 — needs historical data" },
  { key: "risk", label: "Risk Center", planned: "Phase 4 — risk engine" },
  { key: "health", label: "System Health" },
];

function MarketClock() {
  const status = useApi(api.marketStatus, 60_000);
  const [now, setNow] = useState(new Date());
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(id);
  }, []);
  const npt = now.toLocaleTimeString("en-GB", { timeZone: "Asia/Kathmandu" });
  const state = status.data?.state ?? (status.error ? "API ERROR" : "…");
  return (
    <div className="flex items-center gap-3 text-xs">
      <span className="font-mono text-slate-300">{npt} NPT</span>
      <span
        title={status.data?.reason ?? status.error ?? ""}
        className="rounded bg-slate-500/15 px-1.5 py-0.5 font-semibold text-slate-300 ring-1 ring-inset ring-slate-500/40"
      >
        MARKET {state}
      </span>
    </div>
  );
}

export default function App() {
  const [view, setView] = useState<ViewKey>("dashboard");
  const current = NAV.find((n) => n.key === view)!;

  return (
    <div className="flex min-h-screen flex-col">
      <header className="flex h-12 items-center justify-between border-b border-white/[0.06] bg-[#0d1118] px-4">
        <div className="flex items-baseline gap-2">
          <span className="font-semibold tracking-wide text-teal-300">GYANGMI</span>
          <span className="text-xs text-slate-500">NEPSE Agentic Trading</span>
        </div>
        <MarketClock />
      </header>
      <div className="flex flex-1 flex-col md:flex-row">
        <nav className="flex gap-1 overflow-x-auto border-b border-white/[0.06] bg-[#0d1118] p-2 md:w-52 md:flex-col md:border-b-0 md:border-r">
          {NAV.map((n) => (
            <button
              key={n.key}
              onClick={() => setView(n.key)}
              className={`flex items-center justify-between whitespace-nowrap rounded px-3 py-2 text-left text-sm ${
                view === n.key ? "bg-teal-500/10 text-teal-200" : "text-slate-400 hover:bg-white/5"
              }`}
            >
              {n.label}
              {n.planned && <span className="ml-2 text-[9px] uppercase text-slate-600">soon</span>}
            </button>
          ))}
        </nav>
        <main className="flex-1 p-4 md:p-6">
          <h1 className="mb-4 text-lg font-semibold">{current.label}</h1>
          {view === "dashboard" && <Dashboard />}
          {view === "agents" && <Agents />}
          {view === "health" && <SystemHealth />}
          {current.planned && (
            <div className="rounded-lg border border-dashed border-white/10 p-8 text-center text-sm text-slate-500">
              Not built yet. {current.planned}.
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

import type { ReactNode } from "react";
import type { AgentMode, ConnectionStatus, DataState } from "../api/client";

const DATA_STATE_STYLE: Record<DataState, string> = {
  REAL_TIME: "bg-emerald-500/15 text-emerald-300 ring-emerald-500/40",
  DELAYED: "bg-amber-500/15 text-amber-300 ring-amber-500/40",
  HISTORICAL: "bg-sky-500/15 text-sky-300 ring-sky-500/40",
  CACHED: "bg-violet-500/15 text-violet-300 ring-violet-500/40",
  SIMULATED: "bg-fuchsia-500/15 text-fuchsia-300 ring-fuchsia-500/40",
  UNAVAILABLE: "bg-slate-500/15 text-slate-300 ring-slate-500/40",
};

const pill = "inline-flex shrink-0 whitespace-nowrap items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-semibold tracking-wide ring-1 ring-inset";

export function DataStateBadge({ state }: { state: DataState }) {
  return <span className={`${pill} ${DATA_STATE_STYLE[state]}`}>{state.replaceAll("_", " ")}</span>;
}

export function ConnBadge({ status }: { status: ConnectionStatus }) {
  const style =
    status === "CONNECTED"
      ? "bg-emerald-500/15 text-emerald-300 ring-emerald-500/40"
      : status === "DEGRADED"
        ? "bg-amber-500/15 text-amber-300 ring-amber-500/40"
        : status === "DISCONNECTED"
          ? "bg-rose-500/15 text-rose-300 ring-rose-500/40"
          : "bg-slate-500/15 text-slate-400 ring-slate-500/40";
  return <span className={`${pill} ${style}`}>{status.replaceAll("_", " ")}</span>;
}

export function ModeBadge({ mode }: { mode: AgentMode }) {
  const style: Record<AgentMode, string> = {
    LIVE: "bg-rose-500/15 text-rose-300 ring-rose-500/40",
    PAPER: "bg-sky-500/15 text-sky-300 ring-sky-500/40",
    SIGNAL_ONLY: "bg-teal-500/15 text-teal-300 ring-teal-500/40",
    LIMITED: "bg-amber-500/15 text-amber-300 ring-amber-500/40",
    RESEARCH_ONLY: "bg-violet-500/15 text-violet-300 ring-violet-500/40",
    DISABLED: "bg-slate-500/15 text-slate-400 ring-slate-500/40",
  };
  return <span className={`${pill} ${style[mode]}`}>{mode.replaceAll("_", " ")}</span>;
}

export function Dot({ ok }: { ok: boolean }) {
  return <span className={`inline-block h-2 w-2 rounded-full ${ok ? "bg-emerald-400" : "bg-rose-400"}`} />;
}

export function Panel({ title, right, children }: { title: string; right?: ReactNode; children: ReactNode }) {
  return (
    <section className="rounded-lg border border-white/[0.06] bg-[#11151d]">
      <header className="flex items-center justify-between border-b border-white/[0.06] px-4 py-2.5">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400">{title}</h2>
        {right}
      </header>
      <div className="p-4">{children}</div>
    </section>
  );
}

export function Unavailable({ label, reason }: { label: string; reason?: string | null }) {
  return (
    <div className="flex flex-col gap-1.5 rounded bg-black/20 p-3">
      <span className="text-[11px] uppercase tracking-wide text-slate-500">{label}</span>
      <div className="flex items-center justify-between gap-2">
        <span className="font-mono text-lg text-slate-600">—</span>
        <DataStateBadge state="UNAVAILABLE" />
      </div>
      {reason && <p className="text-[11px] leading-snug text-slate-500">{reason}</p>}
    </div>
  );
}

export function ErrorBox({ error, onRetry }: { error: string; onRetry?: () => void }) {
  return (
    <div className="rounded border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-200">
      <div className="font-semibold">Backend unreachable</div>
      <div className="mt-1 font-mono text-xs text-rose-300/80">{error}</div>
      {onRetry && (
        <button onClick={onRetry} className="mt-2 rounded bg-rose-500/20 px-2 py-1 text-xs hover:bg-rose-500/30">
          Retry
        </button>
      )}
    </div>
  );
}

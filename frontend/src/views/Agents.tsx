import { api } from "../api/client";
import { useApi } from "../api/useApi";
import { ErrorBox, ModeBadge, Panel } from "../components/ui";

export function Agents() {
  const { data, error, reload } = useApi(api.agents);
  if (error) return <ErrorBox error={error} onRetry={reload} />;
  if (!data) return <div className="text-sm text-slate-500">Loading…</div>;

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      {data.map((a) => (
        <Panel
          key={a.number}
          title={`Agent ${a.number} · ${a.name}`}
          right={<ModeBadge mode={a.effective_mode} />}
        >
          <p className="text-sm text-slate-300">{a.purpose}</p>
          <dl className="mt-3 grid grid-cols-[110px_1fr] gap-x-3 gap-y-1.5 text-xs">
            <dt className="text-slate-500">Timeframes</dt>
            <dd className="font-mono">{a.timeframes.join(", ")}</dd>
            <dt className="text-slate-500">Overnight</dt>
            <dd>{a.holds_overnight ? "Allowed" : "Flat by session end"}</dd>
            <dt className="text-slate-500">Signal</dt>
            <dd className="text-slate-400">None — strategy not yet implemented, no real data</dd>
            <dt className="text-slate-500">Open positions</dt>
            <dd className="font-mono">{a.open_positions}</dd>
            <dt className="text-slate-500">Why this mode</dt>
            <dd className="text-slate-400">{a.mode_reason}</dd>
            <dt className="text-slate-500">Prerequisites</dt>
            <dd>
              <ul className="list-inside list-disc text-slate-400">
                {a.prerequisites.map((p) => (
                  <li key={p}>{p}</li>
                ))}
              </ul>
            </dd>
          </dl>
          <div className="mt-3 flex justify-end">
            <button
              disabled
              title="Enable/disable controls arrive with authentication and the risk engine"
              className="cursor-not-allowed rounded border border-white/10 px-2 py-1 text-xs text-slate-500"
            >
              Enable / disable (locked)
            </button>
          </div>
        </Panel>
      ))}
    </div>
  );
}

import { api } from "../api/client";
import { useApi } from "../api/useApi";
import { ConnBadge, Dot, ErrorBox, Panel } from "../components/ui";

export function SystemHealth() {
  const health = useApi(api.health, 15_000);
  const rules = useApi(api.marketRules);

  if (health.error) return <ErrorBox error={health.error} onRetry={health.reload} />;
  const h = health.data;
  if (!h) return <div className="text-sm text-slate-500">Loading…</div>;

  return (
    <div className="space-y-4">
      <Panel
        title="Core services"
        right={<span className="text-[11px] text-slate-500">checked {new Date(h.checked_at).toLocaleTimeString()}</span>}
      >
        <ul className="grid gap-2 sm:grid-cols-3">
          {h.components.map((c) => (
            <li key={c.name} className="flex items-center gap-2 rounded bg-black/20 px-3 py-2 text-sm">
              <Dot ok={c.ok} />
              <span className="capitalize">{c.name.replaceAll("_", " ")}</span>
              {c.detail && <span className="ml-auto text-[11px] text-slate-500">{c.detail}</span>}
            </li>
          ))}
        </ul>
        <div className="mt-3 text-xs text-slate-400">
          Live trading:{" "}
          <span className={h.live_trading_enabled ? "text-rose-300" : "text-emerald-300"}>
            {h.live_trading_enabled ? "FLAG ON (no authorized broker — still blocked)" : "DISABLED"}
          </span>{" "}
          · environment: {h.environment}
        </div>
      </Panel>

      <Panel title="Market data providers (priority order)">
        <table className="w-full text-left text-xs">
          <thead className="text-slate-500">
            <tr>
              <th className="py-1.5 font-medium">Provider</th>
              <th className="font-medium">Type</th>
              <th className="font-medium">Authorization</th>
              <th className="font-medium">Connection</th>
              <th className="font-medium">What's needed</th>
            </tr>
          </thead>
          <tbody>
            {h.data_providers.map((p) => (
              <tr key={p.code} className="border-t border-white/[0.05] align-top">
                <td className="py-2 pr-3 font-medium text-slate-200">{p.name}</td>
                <td className="pr-3 text-slate-400">{p.provider_type}</td>
                <td className="pr-3 text-slate-400">{p.authorization.replaceAll("_", " ")}</td>
                <td className="pr-3">
                  <ConnBadge status={p.connection} />
                </td>
                <td className="text-slate-400">{p.setup_instructions}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Panel>

      <Panel title="Broker connection">
        <div className="flex items-center gap-2 text-sm">
          <ConnBadge status={h.broker.connection} />
          <span>{h.broker.name}</span>
        </div>
        {h.broker.notes && <p className="mt-2 text-xs text-slate-400">{h.broker.notes}</p>}
      </Panel>

      <Panel title="Market rules (config/market_rules.json)">
        {rules.error && <ErrorBox error={rules.error} />}
        {rules.data && (
          <ul className="grid gap-1.5 text-xs sm:grid-cols-2">
            {Object.entries(rules.data.rules).map(([k, r]) => {
              const usable = r.verified && r.value !== null && !!r.source;
              return (
                <li key={k} className="flex items-start gap-2 rounded bg-black/20 px-3 py-2">
                  <Dot ok={usable} />
                  <div>
                    <div className="font-mono text-slate-200">{k}</div>
                    <div className="text-slate-500">{usable ? `source: ${r.source}` : "UNVERIFIED — " + (r.notes ?? "")}</div>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </Panel>
    </div>
  );
}

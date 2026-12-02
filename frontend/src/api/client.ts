// Typed client for the GYANGMI backend. No fallback data: if the API fails, callers get an error.

// Same-origin by default: the dev server proxies /api to the backend (see vite.config.ts).
// Set VITE_API_BASE_URL only to point the UI at a different backend on purpose.
const BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? "";

export type DataState =
  | "REAL_TIME"
  | "DELAYED"
  | "HISTORICAL"
  | "CACHED"
  | "SIMULATED"
  | "UNAVAILABLE";

export type ConnectionStatus = "CONNECTED" | "DEGRADED" | "DISCONNECTED" | "NOT_CONFIGURED";

export type AgentMode =
  | "DISABLED"
  | "RESEARCH_ONLY"
  | "LIMITED"
  | "SIGNAL_ONLY"
  | "PAPER"
  | "LIVE";

export interface ProviderStatus {
  code: string;
  name: string;
  provider_type: string;
  authorization: string;
  connection: ConnectionStatus;
  capabilities: string[];
  last_success_at: string | null;
  last_error: string | null;
  setup_instructions: string | null;
}

export interface SystemHealth {
  checked_at: string;
  environment: string;
  live_trading_enabled: boolean;
  components: { name: string; ok: boolean; detail: string | null }[];
  data_providers: ProviderStatus[];
  broker: {
    code: string;
    name: string;
    is_simulated: boolean;
    authorization: string;
    connection: ConnectionStatus;
    capabilities: string[];
    notes: string | null;
  };
  any_real_data_source: boolean;
}

export interface Agent {
  number: number;
  kind: string;
  name: string;
  purpose: string;
  timeframes: string[];
  default_mode: AgentMode;
  effective_mode: AgentMode;
  mode_reason: string;
  prerequisites: string[];
  holds_overnight: boolean;
  signal: null;
  open_positions: number;
}

export interface MarketStatus {
  state: "OPEN" | "CLOSED" | "UNKNOWN";
  nepal_time: string;
  reason: string;
}

export interface MarketRule {
  value: unknown;
  verified: boolean;
  source: string | null;
  notes: string | null;
}

export interface MarketRules {
  exchange: string;
  timezone: string;
  rules: Record<string, MarketRule>;
}

export interface QuoteRecord {
  provider: string;
  symbol: string | null;
  data_state: DataState;
  as_of: string | null;
  fetched_at: string;
  connection_status: ConnectionStatus;
  source_reference: string | null;
  payload: {
    last_price: number;
    change: number | null;
    change_pct: number | null;
    open: number | null;
    high: number | null;
    low: number | null;
    previous_close: number | null;
    volume: number | null;
  } | null;
  message: string | null;
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}/api${path}`);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText} — ${path}`);
  return (await res.json()) as T;
}

export const api = {
  health: () => get<SystemHealth>("/system/health"),
  agents: () => get<Agent[]>("/agents"),
  marketStatus: () => get<MarketStatus>("/market/status"),
  marketRules: () => get<MarketRules>("/market/rules"),
  quote: (symbol: string) => get<QuoteRecord>(`/market/quote/${encodeURIComponent(symbol)}`),
};

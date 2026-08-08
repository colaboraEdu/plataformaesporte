/** API client for BetVision backend. */

export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export const API_PREFIX = "/api/v1";

export function getToken(): string {
  return typeof window !== "undefined" ? localStorage.getItem("access_token") || "" : "";
}

interface RequestOptions {
  method?: string;
  body?: unknown;
  headers?: Record<string, string>;
}

class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
    this.detail = detail;
    this.name = "ApiError";
  }
}

async function request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${API_PREFIX}${endpoint}`, {
    method: options.method || "GET",
    headers,
    body: options.body ? JSON.stringify(options.body) : undefined,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new ApiError(response.status, error.detail || "Request failed");
  }

  return response.json();
}

// ── Auth ────────────────────────────────────────────────────────────────────

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
  full_name: string;
  accepted_terms: boolean;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface UserProfile {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  is_active: boolean;
  is_verified: boolean;
  is_mfa_enabled: boolean;
  role: string;
  plan: string;
  timezone: string;
  language: string;
  theme: string;
  created_at: string | null;
  last_login_at: string | null;
}

export const authApi = {
  register: (data: RegisterRequest) =>
    request<UserProfile>("/auth/register", { method: "POST", body: data }),

  login: (data: LoginRequest) =>
    request<TokenResponse>("/auth/login", { method: "POST", body: data }),

  refresh: (refresh_token: string) =>
    request<TokenResponse>("/auth/refresh", { method: "POST", body: { refresh_token } }),

  getMe: () => request<UserProfile>("/auth/me"),

  setupMfa: () => request<{ secret: string; qr_code_data_uri: string; backup_codes: string[] }>("/auth/mfa/setup"),

  enableMfa: (code: string, backup_codes: string[]) =>
    request<{ message: string }>("/auth/mfa/enable", { method: "POST", body: { code, backup_codes } }),
};

// ── Catalog ─────────────────────────────────────────────────────────────────

export interface Country {
  id: string;
  name: string;
  code: string;
  continent: string | null;
  flag_url: string | null;
}

export interface Competition {
  id: string;
  name: string;
  short_name: string | null;
  slug: string;
  type: string;
  division: number;
  has_full_stats: boolean;
  has_odds: boolean;
  priority: number;
  is_active: boolean;
  logo_url: string | null;
  country: Country | null;
}

export interface Team {
  id: string;
  name: string;
  short_name: string | null;
  slug: string;
  logo_url: string | null;
  is_active: boolean;
}

export interface MatchItem {
  id: string;
  home_team: Team;
  away_team: Team;
  kickoff_time: string;
  status: string;
  home_score: number | null;
  away_score: number | null;
  round: number | null;
  competition?: Competition;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export const catalogApi = {
  getCountries: () => request<Country[]>("/catalog/countries"),

  getCompetitions: (params?: Record<string, string>) => {
    const query = params ? "?" + new URLSearchParams(params).toString() : "";
    return request<PaginatedResponse<Competition>>(`/catalog/competitions${query}`);
  },

  getTeams: (params?: Record<string, string>) => {
    const query = params ? "?" + new URLSearchParams(params).toString() : "";
    return request<Team[]>(`/catalog/teams${query}`);
  },

  getMatches: (params?: Record<string, string>) => {
    const query = params ? "?" + new URLSearchParams(params).toString() : "";
    return request<PaginatedResponse<MatchItem>>(`/catalog/matches${query}`);
  },

  getTodayMatches: () => request<PaginatedResponse<MatchItem>>("/catalog/matches/today"),

  getLiveMatches: () => request<PaginatedResponse<MatchItem>>("/catalog/matches/live"),

  getMatch: (id: string) => request<MatchItem>(`/catalog/matches/${id}`),

  search: (q: string) => request<{ teams: Team[]; competitions: Competition[]; players: unknown[] }>(`/catalog/search?q=${encodeURIComponent(q)}`),
};

// ── Opportunities ──────────────────────────────────────────────────────────

export interface Opportunity {
  rank: number;
  betvision_score: number;
  match_id: string;
  home_team: string;
  away_team: string;
  competition: string;
  kickoff_time: string;
  market: string;
  selection: string;
  selection_slug: string;
  best_odd: number;
  best_bookmaker: string;
  model_probability: number;
  implied_probability: number;
  expected_value_pct: number;
  confidence: number;
  risk_score: number;
  risk_level: string;
  data_quality_score: number;
  stability_score: number;
  explanation: string;
  generated_at: string;
}

export interface OpportunitiesResponse {
  total: number;
  opportunities: Opportunity[];
}

export interface DashboardSummary {
  top_opportunities: {
    rank: number;
    score: number;
    match: string;
    market: string;
    selection: string;
    odd: number;
    ev_pct: number;
    confidence: number;
  }[];
  top_ev_opportunities: {
    rank: number;
    score: number;
    match: string;
    selection: string;
    odd: number;
    ev_pct: number;
  }[];
  stats: {
    today_matches: number;
    live_matches: number;
    total_opportunities: number;
  };
}

export const opportunitiesApi = {
  getOpportunities: (params?: Record<string, string>) => {
    const query = params ? "?" + new URLSearchParams(params).toString() : "";
    return request<OpportunitiesResponse>(`/opportunities${query}`);
  },

  getMatchOpportunities: (matchId: string) =>
    request<{
      match_id: string;
      home_team: string;
      away_team: string;
      total_opportunities: number;
      opportunities: Opportunity[];
    }>(`/opportunities/match/${matchId}`),

  getDashboardSummary: () => request<DashboardSummary>("/opportunities/dashboard"),
};

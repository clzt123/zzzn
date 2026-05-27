/**
 * Typed API client — wraps AuthClient with domain methods.
 *
 * Every method returns a typed Promise. Never manually write fetch() calls
 * in components — always route through these typed methods.
 */
import { authClient } from "@/lib/auth/auth-client";
import type {
  CopilotChatRequest,
  CopilotChatResponse,
  RCAAnalyzeRequest,
  RCAAnalyzeResponse,
  LoginRequest,
  TokenResponse,
  UserProfile,
} from "@/types";

// ---- Auth ----
export const authApi = {
  login: (body: LoginRequest) =>
    authClient.post<TokenResponse>("/auth/login", body),
  me: () => authClient.get<UserProfile>("/auth/me"),
};

// ---- Copilot ----
export const copilotApi = {
  chat: (body: CopilotChatRequest) =>
    authClient.post<CopilotChatResponse>("/copilot/chat", body),
  chatStream: (body: CopilotChatRequest) =>
    authClient.stream("/copilot/chat/stream", body),
};

// ---- RCA ----
export const rcaApi = {
  analyze: (body: RCAAnalyzeRequest) =>
    authClient.post<RCAAnalyzeResponse>("/rca/analyze", body),
  history: () =>
    authClient.get<{ analyses: RCAAnalyzeResponse[] }>("/rca/history"),
};

// ---- Risk ----
export const riskApi = {
  list: () => authClient.get<unknown>("/risk"),
  stats: () => authClient.get<unknown>("/risk/stats"),
};

// ---- Trace ----
export const traceApi = {
  query: (params: Record<string, string>) => {
    const qs = new URLSearchParams(params).toString();
    return authClient.get<unknown>(`/trace?${qs}`);
  },
};

// ---- Report ----
export const reportApi = {
  list: () => authClient.get<unknown>("/report"),
  generate: (body: unknown) => authClient.post<unknown>("/report/generate", body),
};

/**
 * HTTP client with JWT auth injection and automatic token refresh.
 *
 * Every request automatically attaches the Bearer token from the auth store.
 * On 401, attempts a single token refresh before retrying.
 */
import { useAuthStore } from "@/stores/auth-store";
import type { TokenResponse } from "@/types";

const BASE_URL = "/api/v1";

class AuthClient {
  private refreshPromise: Promise<void> | null = null;

  private getToken(): string | null {
    return useAuthStore.getState().accessToken;
  }

  private async refreshAccessToken(): Promise<void> {
    const { refreshToken, setTokens, logout } = useAuthStore.getState();
    if (!refreshToken) {
      logout();
      throw new Error("No refresh token available");
    }

    // Deduplicate concurrent refresh attempts
    if (this.refreshPromise) {
      return this.refreshPromise;
    }

    this.refreshPromise = (async () => {
      try {
        const res = await fetch(`${BASE_URL}/auth/refresh`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });

        if (!res.ok) {
          logout();
          throw new Error("Token refresh failed");
        }

        const data: TokenResponse = await res.json();
        setTokens(data);
      } finally {
        this.refreshPromise = null;
      }
    })();

    return this.refreshPromise;
  }

  async request<T = unknown>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = path.startsWith("http") ? path : `${BASE_URL}${path}`;
    const token = this.getToken();

    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string> | undefined),
    };

    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    let res = await fetch(url, { ...options, headers });

    // Attempt token refresh on 401
    if (res.status === 401 && token) {
      try {
        await this.refreshAccessToken();
        const newToken = this.getToken();
        if (newToken) {
          headers["Authorization"] = `Bearer ${newToken}`;
          res = await fetch(url, { ...options, headers });
        }
      } catch {
        // Refresh failed — bubble original 401
      }
    }

    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      const message =
        (body as { error?: { message?: string } })?.error?.message ??
        res.statusText;
      throw new ApiError(res.status, message, body);
    }

    return res.json();
  }

  get<T = unknown>(path: string): Promise<T> {
    return this.request<T>(path, { method: "GET" });
  }

  post<T = unknown>(path: string, body?: unknown): Promise<T> {
    const init: RequestInit = { method: "POST" };
    if (body !== undefined) {
      init.body = JSON.stringify(body);
    }
    return this.request<T>(path, init);
  }

  stream(
    path: string,
    body?: unknown
  ): Promise<ReadableStream<Uint8Array>> {
    const url = path.startsWith("http") ? path : `${BASE_URL}${path}`;
    const token = this.getToken();
    const headers: Record<string, string> = {};
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const init: RequestInit = {
      method: "POST",
      headers,
    };
    if (body !== undefined) {
      init.body = JSON.stringify(body);
    }

    return fetch(url, init).then((res) => {
      if (!res.ok) throw new Error(`Stream request failed: ${res.status}`);
      if (!res.body) throw new Error("No response body for stream");
      return res.body;
    });
  }
}

export class ApiError extends Error {
  status: number;
  body: unknown;

  constructor(status: number, message: string, body: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.body = body;
  }
}

export const authClient = new AuthClient();

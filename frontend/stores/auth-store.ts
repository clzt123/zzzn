import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { UserProfile, TokenResponse } from "@/types";

export type UserRole = "admin" | "pqe" | "sqe" | "quality_supervisor" | "operator";

interface AuthState {
  // State
  accessToken: string | null;
  refreshToken: string | null;
  user: UserProfile | null;
  isAuthenticated: boolean;

  // Actions
  login: (tokens: TokenResponse, profile: UserProfile) => void;
  logout: () => void;
  setTokens: (tokens: Partial<TokenResponse>) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      isAuthenticated: false,

      login: (tokens, profile) =>
        set({
          accessToken: tokens.access_token,
          refreshToken: tokens.refresh_token,
          user: profile,
          isAuthenticated: true,
        }),

      logout: () =>
        set({
          accessToken: null,
          refreshToken: null,
          user: null,
          isAuthenticated: false,
        }),

      setTokens: (tokens) =>
        set((state) => ({
          accessToken: tokens.access_token ?? state.accessToken,
          refreshToken: tokens.refresh_token ?? state.refreshToken,
        })),
    }),
    {
      name: "quality-ai-auth",
      partialize: (state) => ({
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

/** Hook-compatible selector: returns true if user has one of the given roles */
export function hasRole(user: UserProfile | null, roles: UserRole[]): boolean {
  if (!user) return false;
  return roles.includes(user.role as UserRole);
}

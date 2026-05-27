"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore, hasRole, type UserRole } from "@/stores/auth-store";
import { authApi } from "@/lib/api-client";

export function useAuth() {
  const { user, accessToken, isAuthenticated, login, logout } = useAuthStore();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  const signIn = async (username: string, password: string) => {
    setLoading(true);
    setError(null);
    try {
      const tokens = await authApi.login({ username, password });
      const profile = await authApi.me();
      login(tokens, profile);
      router.push("/dashboard");
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Login failed";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const signOut = () => {
    logout();
    router.push("/login");
  };

  const can = (...roles: UserRole[]) => hasRole(user, roles);

  return {
    user,
    isAuthenticated,
    loading,
    error,
    signIn,
    signOut,
    can,
    accessToken,
  };
}

"use client";

import { useAuthStore } from "@/stores/use-auth-store";

export function useAuth() {
  const user = useAuthStore((state) => state.user);
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const setAuth = useAuthStore((state) => state.setAuth);
  const updateUser = useAuthStore((state) => state.updateUser);
  const clearAuth = useAuthStore((state) => state.clearAuth);

  return {
    user,
    role: user?.role || null,
    isAuthenticated,
    isVerified: user?.is_verified ?? false,
    isActive: user?.is_active ?? false,
    setAuth,
    updateUser,
    logout: clearAuth,
  };
}

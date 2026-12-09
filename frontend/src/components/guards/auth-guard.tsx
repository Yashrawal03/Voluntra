"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { LoadingScreen } from "@/components/common/loading-screen";
import { ROUTES } from "@/config/routes";
import { useAuthStore } from "@/stores/use-auth-store";

interface AuthGuardProps {
  children: React.ReactNode;
  adminOnly?: boolean;
}

export function AuthGuard({ children, adminOnly = false }: AuthGuardProps) {
  const router = useRouter();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const user = useAuthStore((state) => state.user);

  useEffect(() => {
    if (!isAuthenticated) {
      const redirectUrl = adminOnly ? ROUTES.ADMIN.LOGIN : ROUTES.AUTH.LOGIN;
      router.replace(redirectUrl);
    } else if (adminOnly && user?.role !== "admin") {
      router.replace("/unauthorized");
    }
  }, [isAuthenticated, user, adminOnly, router]);

  if (!isAuthenticated) {
    return <LoadingScreen message="Checking authentication status..." />;
  }

  if (adminOnly && user?.role !== "admin") {
    return <LoadingScreen message="Verifying permissions..." />;
  }

  return <>{children}</>;
}

"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { LoadingScreen } from "@/components/common/loading-screen";
import { ROUTES } from "@/config/routes";
import { useAuthStore } from "@/stores/use-auth-store";

export function GuestGuard({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const user = useAuthStore((state) => state.user);

  useEffect(() => {
    if (isAuthenticated && user) {
      if (user.role === "admin") {
        router.replace(ROUTES.ADMIN.DASHBOARD);
      } else if (user.role === "organizer") {
        router.replace(ROUTES.ORGANIZER.DASHBOARD);
      } else {
        router.replace(ROUTES.VOLUNTEER.DASHBOARD);
      }
    }
  }, [isAuthenticated, user, router]);

  if (isAuthenticated) {
    return <LoadingScreen message="Redirecting to your dashboard..." />;
  }

  return <>{children}</>;
}

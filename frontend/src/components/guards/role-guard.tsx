"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { LoadingScreen } from "@/components/common/loading-screen";
import { useAuthStore } from "@/stores/use-auth-store";
import { UserRole } from "@/types/user.types";

interface RoleGuardProps {
  children: React.ReactNode;
  allowedRoles: UserRole[];
}

export function RoleGuard({ children, allowedRoles }: RoleGuardProps) {
  const router = useRouter();
  const user = useAuthStore((state) => state.user);

  useEffect(() => {
    if (user && !allowedRoles.includes(user.role)) {
      router.replace("/unauthorized");
    }
  }, [user, allowedRoles, router]);

  if (!user || !allowedRoles.includes(user.role)) {
    return <LoadingScreen message="Verifying role permissions..." />;
  }

  return <>{children}</>;
}

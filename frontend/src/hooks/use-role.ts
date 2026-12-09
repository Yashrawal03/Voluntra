"use client";

import { ROLES } from "@/config/constants";
import { useAuthStore } from "@/stores/use-auth-store";
import { UserRole } from "@/types/user.types";

export function useRole() {
  const user = useAuthStore((state) => state.user);
  const role = user?.role || null;

  const isVolunteer = role === ROLES.VOLUNTEER;
  const isOrganizer = role === ROLES.ORGANIZER;
  const isAdmin = role === ROLES.ADMIN;

  const hasRole = (allowedRoles: UserRole[]): boolean => {
    if (!role) return false;
    return allowedRoles.includes(role);
  };

  return {
    role,
    isVolunteer,
    isOrganizer,
    isAdmin,
    hasRole,
  };
}

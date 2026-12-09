"use client";

import Link from "next/link";
import { ShieldX } from "lucide-react";

import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/stores/use-auth-store";

export default function UnauthorizedPage() {
  const user = useAuthStore((state) => state.user);

  const getHomePath = () => {
    if (!user) return "/login";
    if (user.role === "admin") return "/admin/dashboard";
    if (user.role === "organizer") return "/organizer/dashboard";
    return "/dashboard";
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center p-6 text-center bg-slate-50 dark:bg-slate-950">
      <div className="mb-4 rounded-full bg-red-100 p-4 text-red-600 dark:bg-red-950/50 dark:text-red-400">
        <ShieldX className="h-12 w-12" />
      </div>
      <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
        403 — Access Forbidden
      </h1>
      <p className="mt-2 max-w-md text-sm text-slate-500 dark:text-slate-400">
        You do not have the required role permissions to access this page.
      </p>
      <Link href={getHomePath()} className="mt-6">
        <Button>Return to Dashboard</Button>
      </Link>
    </div>
  );
}

"use client";

import { useState } from "react";

import { AuthGuard } from "@/components/guards/auth-guard";
import { RoleGuard } from "@/components/guards/role-guard";
import { DashboardHeader } from "@/components/common/dashboard-header";
import { Sidebar } from "@/components/common/sidebar";
import { ADMIN_NAV_ITEMS } from "@/config/navigation";

export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <AuthGuard adminOnly>
      <RoleGuard allowedRoles={["admin"]}>
        <div className="flex min-h-screen bg-slate-950 font-sans text-slate-100 selection:bg-red-500 selection:text-white">
          {/* Sidebar */}
          <Sidebar
            navItems={ADMIN_NAV_ITEMS}
            roleTitle="Admin Suite"
            isMobileOpen={mobileOpen}
            onMobileClose={() => setMobileOpen(false)}
          />

          {/* Main Workspace Area */}
          <div className="flex flex-1 flex-col min-w-0">
            <DashboardHeader onMobileMenuToggle={() => setMobileOpen(true)} />
            <main className="flex-1 p-4 sm:p-6 md:p-8 max-w-7xl w-full mx-auto">
              {children}
            </main>
          </div>
        </div>
      </RoleGuard>
    </AuthGuard>
  );
}

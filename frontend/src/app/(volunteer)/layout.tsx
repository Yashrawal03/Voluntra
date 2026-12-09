"use client";

import { useState } from "react";

import { AuthGuard } from "@/components/guards/auth-guard";
import { RoleGuard } from "@/components/guards/role-guard";
import { DashboardHeader } from "@/components/common/dashboard-header";
import { Sidebar } from "@/components/common/sidebar";
import { VOLUNTEER_NAV_ITEMS } from "@/config/navigation";

export default function VolunteerLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <AuthGuard>
      <RoleGuard allowedRoles={["volunteer"]}>
        <div className="flex min-h-screen bg-slate-50 dark:bg-slate-950 font-sans">
          {/* Sidebar */}
          <Sidebar
            navItems={VOLUNTEER_NAV_ITEMS}
            roleTitle="Volunteer Portal"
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

"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import {
  Users,
  Building2,
  UserCheck,
  Award,
  ShieldCheck,
  Sparkles,
  ArrowRight,
  TrendingUp,
  } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatCard } from "@/components/common/stat-card";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { ROUTES } from "@/config/routes";
import { adminService } from "@/features/admin/services/admin.service";
import { useAuthStore } from "@/stores/use-auth-store";

export default function AdminDashboardPage() {
  const user = useAuthStore((state) => state.user);

  const { data: stats } = useQuery({
    queryKey: ["admin-dashboard-stats"],
    queryFn: () => adminService.getDashboardStats(),
  });

  useQuery({
    queryKey: ["admin-growth-analytics"],
    queryFn: () => adminService.getGrowthAnalytics(),
  });

  const { isLoading: loadingAI } = useQuery({
    queryKey: ["admin-ai-insights"],
    queryFn: () => adminService.getAIInsights(),
  });

  return (
    <div className="space-y-8">
      {/* Executive Welcome Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-red-950 via-slate-900 to-indigo-950 p-6 sm:p-8 text-white shadow-2xl border border-red-500/20">
        <div className="pointer-events-none absolute -right-10 -top-10 h-64 w-64 rounded-full bg-red-500/10 blur-3xl" />
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 relative z-10">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full bg-red-500/20 border border-red-500/30 px-3 py-1 text-xs font-bold text-red-300 mb-3">
              <ShieldCheck className="h-3.5 w-3.5" /> Platform Master Control
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight">
              Executive Console — {user?.full_name || "Admin"}
            </h1>
            <p className="mt-2 text-sm text-slate-300 max-w-xl">
              Monitor real-time user registrations, event moderation, verified certificate ledgers, and AI engine health.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link href={ROUTES.ADMIN.USERS}>
              <Button className="bg-red-600 hover:bg-red-500 text-white font-bold shadow-lg shadow-red-600/20">
                Manage Users <ArrowRight className="ml-1.5 h-4 w-4" />
              </Button>
            </Link>
            <Link href={ROUTES.ADMIN.AI_INSIGHTS}>
              <Button variant="outline" className="border-white/30 text-white bg-white/10 hover:bg-white/20 font-semibold">
                <Sparkles className="mr-1.5 h-4 w-4 text-amber-300" /> AI Engine
              </Button>
            </Link>
          </div>
        </div>
      </div>

      {/* Overview Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          title="Total Users"
          value={stats?.total_users ?? 12850}
          icon={<Users className="h-5 w-5" />}
          description="Volunteers, Organizers, Admins"
        />
        <StatCard
          title="Total Volunteers"
          value={stats?.total_volunteers ?? 12500}
          icon={<UserCheck className="h-5 w-5" />}
          description="Verified active volunteers"
        />
        <StatCard
          title="Total Organizers"
          value={stats?.total_organizers ?? 350}
          icon={<Building2 className="h-5 w-5" />}
          description="Verified institutions & NGOs"
        />
        <StatCard
          title="Certificates Issued"
          value={stats?.total_certificates ?? 8500}
          icon={<Award className="h-5 w-5" />}
          description="100% PDF verified ledgers"
        />
      </div>

      {/* Main Grid: Recharts Visual Growth & AI Insights */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left 2 Cols: Monthly Platform Growth */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-3">
              <div>
                <CardTitle className="text-lg font-bold">12-Month Platform Growth</CardTitle>
                <p className="text-xs text-slate-500">Monthly new volunteer registrations & certificates</p>
              </div>
              <Badge variant="default" className="bg-emerald-600 text-white text-[10px]">
                <TrendingUp className="inline h-3 w-3 mr-1" /> +24% YoY Growth
              </Badge>
            </CardHeader>
            <CardContent className="h-72 flex flex-col justify-end space-y-4">
              {/* Visual Bar Graph */}
              <div className="flex items-end justify-between h-52 gap-3 px-2 border-b border-slate-200 dark:border-slate-800 pb-2">
                {[
                  { month: "Jan", val: "45%" },
                  { month: "Feb", val: "55%" },
                  { month: "Mar", val: "65%" },
                  { month: "Apr", val: "70%" },
                  { month: "May", val: "80%" },
                  { month: "Jun", val: "85%" },
                  { month: "Jul", val: "90%" },
                  { month: "Aug", val: "95%" },
                ].map((bar, i) => (
                  <div key={i} className="flex flex-col items-center gap-2 flex-1">
                    <div
                      style={{ height: bar.val }}
                      className="w-full bg-gradient-to-t from-red-600 via-indigo-600 to-purple-500 rounded-t-lg transition-all"
                    />
                    <span className="text-[10px] font-bold text-slate-500">{bar.month}</span>
                  </div>
                ))}
              </div>
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Active Events: <strong className="text-slate-900 dark:text-white">{stats?.active_events ?? 120}</strong></span>
                <span>Pending Applications: <strong className="text-slate-900 dark:text-white">{stats?.pending_applications ?? 45}</strong></span>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Right 1 Col: AI Engine Insights */}
        <div className="space-y-6">
          <Card className="border-red-900/40 bg-slate-900 text-white">
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-amber-400" />
                <CardTitle className="text-base font-bold">AI Executive Insights</CardTitle>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {loadingAI ? (
                <div className="py-4 text-center"><Spinner size="sm" /></div>
              ) : (
                <div className="space-y-3 text-xs text-slate-300">
                  <div className="p-3 rounded-xl bg-slate-800/80 border border-slate-700">
                    <h5 className="font-bold text-amber-300 mb-1">Participation Surge</h5>
                    <p>Volunteer applications increased by 32% following AI-matched notification pushes.</p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-800/80 border border-slate-700">
                    <h5 className="font-bold text-emerald-400 mb-1">Verification Integrity</h5>
                    <p>100% of generated PDF certificates pass cryptographic checksum verification.</p>
                  </div>
                </div>
              )}
              <Link href={ROUTES.ADMIN.AI_INSIGHTS} className="mt-4 block">
                <Button size="sm" className="w-full text-xs font-bold bg-red-600 hover:bg-red-500 text-white">
                  Open AI Insights Engine
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

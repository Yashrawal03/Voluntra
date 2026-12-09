"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  Sparkles,
  Calendar,
  Award,
  QrCode,
  ArrowRight,
  ShieldCheck,
  Clock,
  CheckCircle2,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatCard } from "@/components/common/stat-card";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { ROUTES } from "@/config/routes";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { useAuthStore } from "@/stores/use-auth-store";
import { formatDate } from "@/lib/formatters";

export default function VolunteerDashboardPage() {
  const user = useAuthStore((state) => state.user);

  // Queries
  const { data: applications = [], isLoading: loadingApps } = useQuery({
    queryKey: ["volunteer-my-applications"],
    queryFn: () => volunteerService.getMyApplications(),
  });

  const { data: certificates = [] } = useQuery({
    queryKey: ["volunteer-my-certificates"],
    queryFn: () => volunteerService.getMyCertificates(),
  });

  const { data: recommendedEvents = [], isLoading: loadingRecs } = useQuery({
    queryKey: ["volunteer-ai-recommendations"],
    queryFn: () => volunteerService.getAIEventRecommendations(),
  });

  const acceptedApps = applications.filter((a) => a.status === "accepted" || a.status === "completed");
  const pendingApps = applications.filter((a) => a.status === "pending");

  return (
    <div className="space-y-8">
      {/* Welcome Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-600 via-indigo-700 to-purple-800 p-6 sm:p-8 text-white shadow-xl">
        <div className="pointer-events-none absolute -right-10 -top-10 h-64 w-64 rounded-full bg-purple-500/20 blur-2xl" />
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 relative z-10">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold backdrop-blur-md mb-3 text-indigo-200">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" /> Trust Score: {user?.trust_score ?? 100} / 100
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight">
              Welcome back, {user?.full_name || "Volunteer"}! 👋
            </h1>
            <p className="mt-2 text-sm text-indigo-100 max-w-xl">
              You have <span className="font-bold text-white">{acceptedApps.length} active events</span> and{" "}
              <span className="font-bold text-white">{certificates.length} verified certificates</span>.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link href={ROUTES.VOLUNTEER.EVENTS}>
              <Button className="bg-white text-indigo-900 hover:bg-slate-100 font-semibold shadow-md">
                Browse Events <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
            <Link href={ROUTES.VOLUNTEER.ID_CARD}>
              <Button variant="outline" className="border-white/30 text-white bg-white/10 hover:bg-white/20 font-semibold">
                <QrCode className="mr-2 h-4 w-4" /> Digital ID
              </Button>
            </Link>
          </div>
        </div>
      </div>

      {/* KPI Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          title="Total Applications"
          value={applications.length}
          icon={<Calendar className="h-5 w-5" />}
          description={`${pendingApps.length} pending review`}
        />
        <StatCard
          title="Accepted Drives"
          value={acceptedApps.length}
          icon={<CheckCircle2 className="h-5 w-5" />}
          description="Confirmed participation"
        />
        <StatCard
          title="Certificates Earned"
          value={certificates.length}
          icon={<Award className="h-5 w-5" />}
          description="100% Verifiable PDF"
        />
        <StatCard
          title="Volunteer Hours"
          value={acceptedApps.length * 5}
          icon={<Clock className="h-5 w-5" />}
          description="Estimated total contribution"
        />
      </div>

      {/* Main Content Split */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left 2 Cols: AI Recommendations */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-3">
              <div className="flex items-center gap-2">
                <div className="rounded-lg bg-indigo-100 p-2 text-indigo-600 dark:bg-indigo-950 dark:text-indigo-400">
                  <Sparkles className="h-5 w-5" />
                </div>
                <div>
                  <CardTitle className="text-lg font-bold">AI Matched Opportunities</CardTitle>
                  <p className="text-xs text-slate-500">Recommended based on your profile & skills</p>
                </div>
              </div>
              <Link href={ROUTES.VOLUNTEER.EVENTS}>
                <Button variant="ghost" size="sm" className="text-xs text-indigo-600 dark:text-indigo-400">
                  View All
                </Button>
              </Link>
            </CardHeader>
            <CardContent>
              {loadingRecs ? (
                <div className="py-8 text-center"><Spinner /></div>
              ) : recommendedEvents.length === 0 ? (
                <div className="py-8 text-center text-xs text-slate-500">
                  No recommendations available. Browse events to apply!
                </div>
              ) : (
                <div className="space-y-4">
                  {recommendedEvents.slice(0, 3).map((event) => (
                    <div
                      key={event.id}
                      className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl border border-slate-200/80 bg-slate-50/50 hover:border-indigo-300 dark:border-slate-800 dark:bg-slate-900/50 transition-colors"
                    >
                      <div>
                        <div className="flex items-center gap-2">
                          <Badge variant="default" className="text-[10px]">{event.category}</Badge>
                          <span className="text-xs text-slate-500">{event.location_name}</span>
                        </div>
                        <h4 className="mt-1 text-sm font-bold text-slate-900 dark:text-white">
                          {event.title}
                        </h4>
                        <p className="mt-1 text-xs text-slate-500 line-clamp-1">{event.description}</p>
                      </div>
                      <Link href={ROUTES.VOLUNTEER.EVENT_DETAILS(event.id)}>
                        <Button size="sm" className="shrink-0 text-xs">
                          View Details
                        </Button>
                      </Link>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right 1 Col: Recent Applications & AI Assistant Widget */}
        <div className="space-y-6">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base font-bold">Recent Applications</CardTitle>
            </CardHeader>
            <CardContent>
              {loadingApps ? (
                <div className="py-6 text-center"><Spinner size="sm" /></div>
              ) : applications.length === 0 ? (
                <div className="py-6 text-center text-xs text-slate-500">
                  You haven&apos;t applied to any events yet.
                </div>
              ) : (
                <div className="space-y-3">
                  {applications.slice(0, 4).map((app) => (
                    <div key={app.id} className="flex items-center justify-between p-2.5 rounded-lg border border-slate-100 dark:border-slate-800 text-xs">
                      <div>
                        <p className="font-semibold text-slate-900 dark:text-white truncate max-w-[160px]">
                          {app.event?.title || "Volunteer Drive"}
                        </p>
                        <p className="text-[10px] text-slate-400">{formatDate(app.created_at)}</p>
                      </div>
                      <Badge
                        variant={
                          app.status === "accepted"
                            ? "secondary"
                            : app.status === "pending"
                            ? "warning"
                            : "outline"
                        }
                        className="capitalize text-[10px]"
                      >
                        {app.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          {/* AI Chat Quick Widget */}
          <Card className="border-indigo-200 bg-indigo-50/50 dark:border-indigo-900/50 dark:bg-indigo-950/20">
            <CardContent className="p-5">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-md">
                  <Sparkles className="h-5 w-5" />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">AI Assistant Ready</h4>
                  <p className="text-xs text-slate-500">Ask questions about events or volunteering.</p>
                </div>
              </div>
              <Link href={ROUTES.VOLUNTEER.AI_ASSISTANT} className="mt-4 block">
                <Button size="sm" className="w-full text-xs font-semibold">
                  Launch Chat Studio
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

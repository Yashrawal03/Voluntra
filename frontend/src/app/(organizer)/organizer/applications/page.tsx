"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { CheckCircle2, XCircle, Search, User } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { organizerService } from "@/features/organizer/services/organizer.service";
import { formatDate } from "@/lib/formatters";

export default function ApplicationsReviewPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");

  const { data: eventsData, isLoading: loadingEvents } = useQuery({
    queryKey: ["organizer-my-events-for-apps"],
    queryFn: () => organizerService.getMyEvents({ page_size: 10 }),
  });

  const events = eventsData?.data || [];

  const { data: applications = [], isLoading: loadingApps } = useQuery({
    queryKey: ["organizer-all-applications-list"],
    queryFn: async () => {
      if (events.length === 0) return [];
      const results = await Promise.all(
        events.map((e) => organizerService.getEventApplications(e.id).catch(() => []))
      );
      return results.flat();
    },
    enabled: events.length > 0,
  });

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: "accepted" | "rejected" | "completed" }) =>
      organizerService.updateApplicationStatus(id, status),
    onSuccess: (_, vars) => {
      toast.success(`Application marked as ${vars.status}!`);
      queryClient.invalidateQueries({ queryKey: ["organizer-all-applications-list"] });
    },
    onError: (err: unknown) => {
      const axiosError = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(axiosError.response?.data?.error?.message || "Failed to update status.");
    },
  });

  const filteredApps = applications.filter((app) => {
    const matchesStatus = statusFilter === "all" || app.status === statusFilter;
    const matchesSearch =
      !search ||
      (app.volunteer?.full_name || "").toLowerCase().includes(search.toLowerCase()) ||
      (app.event?.title || "").toLowerCase().includes(search.toLowerCase());
    return matchesStatus && matchesSearch;
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Volunteer Applications Review"
        description="Screen, approve, or reject volunteer candidate applications across your events."
      />

      {/* Filter Tabs & Search Bar */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 shadow-sm">
        <div className="flex items-center gap-2 overflow-x-auto w-full sm:w-auto">
          {["all", "pending", "accepted", "rejected", "completed"].map((st) => (
            <button
              key={st}
              onClick={() => setStatusFilter(st)}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold capitalize transition-colors shrink-0 ${
                statusFilter === st
                  ? "bg-indigo-600 text-white"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-400"
              }`}
            >
              {st}
            </button>
          ))}
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <Input
            placeholder="Search volunteer name or event..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9"
          />
        </div>
      </div>

      {/* Applications List */}
      {loadingEvents || loadingApps ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : filteredApps.length === 0 ? (
        <EmptyState
          title="No Applications Found"
          description="No volunteer applications matching your criteria."
        />
      ) : (
        <div className="space-y-4">
          {filteredApps.map((app) => (
            <Card key={app.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-6 flex flex-col md:flex-row md:items-center justify-between gap-6">
                <div className="space-y-2">
                  <div className="flex items-center gap-3">
                    <Badge
                      variant={
                        app.status === "accepted"
                          ? "secondary"
                          : app.status === "pending"
                          ? "warning"
                          : "outline"
                      }
                      className="capitalize font-bold text-xs"
                    >
                      {app.status}
                    </Badge>
                    <span className="text-xs text-slate-400">Received {formatDate(app.created_at)}</span>
                  </div>

                  <div>
                    <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                      <User className="h-4 w-4 text-indigo-600" /> {app.volunteer?.full_name || "Applicant Volunteer"}
                    </h3>
                    <p className="text-xs text-slate-500 font-medium">Event: {app.event?.title || "Community Drive"}</p>
                  </div>

                  {app.motivation_statement && (
                    <p className="text-xs text-slate-500 italic max-w-xl line-clamp-2">
                      &quot;{app.motivation_statement}&quot;
                    </p>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  {app.status === "pending" && (
                    <>
                      <Button
                        size="sm"
                        onClick={() => updateStatusMutation.mutate({ id: app.id, status: "accepted" })}
                        className="bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs"
                      >
                        <CheckCircle2 className="mr-1 h-3.5 w-3.5" /> Approve
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => updateStatusMutation.mutate({ id: app.id, status: "rejected" })}
                        className="text-red-600 border-red-200 hover:bg-red-50 text-xs font-semibold"
                      >
                        <XCircle className="mr-1 h-3.5 w-3.5" /> Reject
                      </Button>
                    </>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { Search, Ban } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { formatDate } from "@/lib/formatters";

export default function MyApplicationsPage() {
  const queryClient = useQueryClient();
  const [filterStatus, setFilterStatus] = useState<string>("all");
  const [search, setSearch] = useState("");

  const { data: applications = [], isLoading } = useQuery({
    queryKey: ["volunteer-my-applications"],
    queryFn: () => volunteerService.getMyApplications(),
  });

  const cancelMutation = useMutation({
    mutationFn: (id: string) => volunteerService.cancelApplication(id),
    onSuccess: () => {
      toast.success("Application withdrawn successfully.");
      queryClient.invalidateQueries({ queryKey: ["volunteer-my-applications"] });
    },
    onError: (err: unknown) => {
      const axiosError = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(axiosError.response?.data?.error?.message || "Failed to withdraw application.");
    },
  });

  const filteredApps = applications.filter((app) => {
    const matchesStatus = filterStatus === "all" || app.status === filterStatus;
    const matchesSearch =
      !search ||
      (app.event?.title || "").toLowerCase().includes(search.toLowerCase()) ||
      (app.motivation_statement || "").toLowerCase().includes(search.toLowerCase());
    return matchesStatus && matchesSearch;
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="My Applications"
        description="Track the status of all your volunteer applications and event enrollments."
      />

      {/* Filter Tabs & Search Bar */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 shadow-sm">
        <div className="flex items-center gap-2 overflow-x-auto w-full sm:w-auto">
          {["all", "pending", "accepted", "completed", "cancelled"].map((status) => (
            <button
              key={status}
              onClick={() => setFilterStatus(status)}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold capitalize transition-colors shrink-0 ${
                filterStatus === status
                  ? "bg-indigo-600 text-white"
                  : "bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-400"
              }`}
            >
              {status}
            </button>
          ))}
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <Input
            placeholder="Search applications..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9"
          />
        </div>
      </div>

      {/* Applications List */}
      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : filteredApps.length === 0 ? (
        <EmptyState
          title="No Applications Found"
          description="You don't have any applications matching the selected criteria."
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
                    <span className="text-xs text-slate-400">Applied on {formatDate(app.created_at)}</span>
                  </div>

                  <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                    {app.event?.title || "Volunteer Event Drive"}
                  </h3>

                  {app.motivation_statement && (
                    <p className="text-xs text-slate-500 italic max-w-xl line-clamp-2">
                      &quot;{app.motivation_statement}&quot;
                    </p>
                  )}
                </div>

                <div className="flex items-center gap-3">
                  {app.status === "pending" && (
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => cancelMutation.mutate(app.id)}
                      disabled={cancelMutation.isPending}
                      className="text-red-600 border-red-200 hover:bg-red-50 text-xs font-semibold"
                    >
                      <Ban className="mr-1.5 h-3.5 w-3.5" /> Withdraw Application
                    </Button>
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

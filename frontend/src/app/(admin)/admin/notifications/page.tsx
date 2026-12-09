"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function AdminNotificationsPage() {
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["admin-notifications-page"],
    queryFn: () => adminService.getNotifications(),
  });

  const markAllReadMutation = useMutation({
    mutationFn: () => adminService.markAllNotificationsRead(),
    onSuccess: () => {
      toast.success("All notifications marked as read.");
      queryClient.invalidateQueries({ queryKey: ["admin-notifications-page"] });
    },
  });

  const notifications = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Admin System Notifications"
        description="System security alerts, organizer verification requests, and platform logs."
        action={
          <Button
            variant="outline"
            size="sm"
            onClick={() => markAllReadMutation.mutate()}
            disabled={markAllReadMutation.isPending || notifications.length === 0}
          >
            <CheckCheck className="mr-1.5 h-4 w-4" /> Mark All Read
          </Button>
        }
      />

      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : notifications.length === 0 ? (
        <EmptyState title="No Notifications" description="Admin notifications inbox is clear." />
      ) : (
        <div className="space-y-3">
          {notifications.map((n) => (
            <Card key={n.id} className="border-red-900/40 bg-slate-900">
              <CardContent className="p-4 flex items-start gap-4">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-red-950 text-red-400 border border-red-800">
                  <Bell className="h-5 w-5" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <h4 className="text-sm font-bold text-white">{n.title}</h4>
                    <span className="text-[10px] text-slate-500">{formatDate(n.created_at)}</span>
                  </div>
                  <p className="mt-1 text-xs text-slate-300 leading-relaxed">{n.message}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

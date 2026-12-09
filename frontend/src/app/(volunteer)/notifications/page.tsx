"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { formatDate } from "@/lib/formatters";

export default function NotificationsPage() {
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["volunteer-notifications-page"],
    queryFn: () => volunteerService.getNotifications(),
  });

  const markAllReadMutation = useMutation({
    mutationFn: () => volunteerService.markAllNotificationsRead(),
    onSuccess: () => {
      toast.success("All notifications marked as read.");
      queryClient.invalidateQueries({ queryKey: ["volunteer-notifications-page"] });
    },
  });

  const notifications = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Notifications Center"
        description="Stay informed on application status updates, AI event matches, and earned certificates."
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
        <EmptyState
          title="No Notifications"
          description="You are all caught up! Updates regarding your event applications will appear here."
        />
      ) : (
        <div className="space-y-3">
          {notifications.map((n) => (
            <Card key={n.id} className={!n.is_read ? "border-indigo-200 bg-indigo-50/30 dark:border-indigo-900/50" : ""}>
              <CardContent className="p-4 flex items-start gap-4">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-100 text-indigo-600 dark:bg-indigo-950 dark:text-indigo-400">
                  <Bell className="h-5 w-5" />
                </div>
                <div className="flex-1">
                  <div className="flex items-center justify-between">
                    <h4 className="text-sm font-bold text-slate-900 dark:text-white">{n.title}</h4>
                    <span className="text-[10px] text-slate-400">{formatDate(n.created_at)}</span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{n.message}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

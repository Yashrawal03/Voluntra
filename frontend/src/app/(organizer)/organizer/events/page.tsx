"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import {
  PlusCircle,
  Search,
  Calendar,
  MapPin,
  Edit,
  Trash2,
  FileCheck2,
  LayoutGrid,
  List,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { ROUTES } from "@/config/routes";
import { organizerService } from "@/features/organizer/services/organizer.service";
import { formatDate } from "@/lib/formatters";

export default function ManagedEventsPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [page] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ["organizer-managed-events", page, search, status],
    queryFn: () =>
      organizerService.getMyEvents({
        page,
        page_size: 9,
        search: search || undefined,
        status: status || undefined,
      }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => organizerService.deleteEvent(id),
    onSuccess: () => {
      toast.success("Event deleted successfully.");
      queryClient.invalidateQueries({ queryKey: ["organizer-managed-events"] });
    },
    onError: (err: unknown) => {
      const axiosError = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(axiosError.response?.data?.error?.message || "Failed to delete event.");
    },
  });

  const events = data?.data || data?.items || [];


  return (
    <div className="space-y-6">
      <PageHeader
        title="Managed Volunteer Events"
        description="View, edit, and organize all community drives posted under your profile."
        action={
          <Link href={ROUTES.ORGANIZER.CREATE_EVENT}>
            <Button className="font-semibold shadow-md">
              <PlusCircle className="mr-2 h-4 w-4" /> Create New Event
            </Button>
          </Link>
        }
      />

      {/* Filters Bar */}
      <div className="flex flex-col md:flex-row items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 shadow-sm">
        <div className="relative flex-1 w-full">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <Input
            placeholder="Search managed events..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9"
          />
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto">
          <Select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="w-full md:w-40"
          >
            <option value="">All Statuses</option>
            <option value="draft">Draft</option>
            <option value="published">Published</option>
            <option value="completed">Completed</option>
          </Select>

          <div className="flex items-center rounded-xl border border-slate-200 p-1 dark:border-slate-800">
            <button
              onClick={() => setViewMode("grid")}
              className={`rounded-lg p-1.5 transition-colors ${
                viewMode === "grid" ? "bg-indigo-600 text-white" : "text-slate-500"
              }`}
            >
              <LayoutGrid className="h-4 w-4" />
            </button>
            <button
              onClick={() => setViewMode("list")}
              className={`rounded-lg p-1.5 transition-colors ${
                viewMode === "list" ? "bg-indigo-600 text-white" : "text-slate-500"
              }`}
            >
              <List className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Events Grid / List */}
      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : events.length === 0 ? (
        <EmptyState
          title="No Managed Events"
          description="You haven't created any events matching your filter."
          actionLabel="Create Event"
          onAction={() => window.location.href = ROUTES.ORGANIZER.CREATE_EVENT}
        />
      ) : (
        <div className={viewMode === "grid" ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" : "space-y-4"}>
          {events.map((event) => (
            <Card key={event.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-5 flex flex-col justify-between h-full space-y-4">
                <div>
                  <div className="flex items-center justify-between">
                    <Badge variant="default" className="capitalize text-[10px]">{event.category}</Badge>
                    <span className="text-xs text-slate-400 font-semibold uppercase">{event.status}</span>
                  </div>

                  <h3 className="mt-3 text-lg font-bold text-slate-900 dark:text-white line-clamp-1">
                    {event.title}
                  </h3>

                  <p className="mt-1 text-xs text-slate-500 line-clamp-2">{event.description}</p>
                </div>

                <div className="space-y-1.5 pt-3 border-t border-slate-100 dark:border-slate-800 text-xs text-slate-500">
                  <div className="flex items-center gap-2">
                    <Calendar className="h-3.5 w-3.5 text-indigo-500" />
                    <span>{formatDate(event.start_time)}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <MapPin className="h-3.5 w-3.5 text-emerald-500" />
                    <span className="truncate">{event.location_name || "Location TBD"}</span>
                  </div>
                </div>

                <div className="flex items-center gap-2 pt-2">
                  <Link href={ROUTES.ORGANIZER.EVENT_APPLICATIONS(event.id)} className="flex-1">
                    <Button variant="outline" size="sm" className="w-full text-xs font-semibold">
                      <FileCheck2 className="mr-1 h-3.5 w-3.5" /> Applications
                    </Button>
                  </Link>
                  <Link href={ROUTES.ORGANIZER.EDIT_EVENT(event.id)}>
                    <Button variant="outline" size="sm" className="px-2.5">
                      <Edit className="h-3.5 w-3.5 text-slate-600" />
                    </Button>
                  </Link>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      if (confirm("Are you sure you want to delete this event?")) {
                        deleteMutation.mutate(event.id);
                      }
                    }}
                    className="px-2.5 text-red-600 border-red-200 hover:bg-red-50"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

"use client";

import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Calendar, Users, FileCheck2, ArrowLeft, Edit } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { ROUTES } from "@/config/routes";
import { organizerService } from "@/features/organizer/services/organizer.service";

export default function OrganizerEventDetailsPage() {
  const params = useParams();
  const router = useRouter();
  const id = (params.id as string) || "";

  const { data: event, isLoading } = useQuery({
    queryKey: ["organizer-event-detail-page", id],
    queryFn: () => organizerService.getEventById(id),
    enabled: !!id,
  });

  const { data: applications = [] } = useQuery({
    queryKey: ["organizer-event-applications-list", id],
    queryFn: () => organizerService.getEventApplications(id),
    enabled: !!id,
  });

  if (isLoading) {
    return <div className="py-20 text-center"><Spinner size="lg" /></div>;
  }

  if (!event) {
    return <div className="py-20 text-center text-xs text-slate-500">Event not found.</div>;
  }

  const accepted = applications.filter((a) => a.status === "accepted").length;
  const pending = applications.filter((a) => a.status === "pending").length;

  return (
    <div className="space-y-6">
      <button
        onClick={() => router.back()}
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-900 dark:hover:text-white transition-colors"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Events
      </button>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Badge variant="default" className="capitalize text-xs">{event.category}</Badge>
            <span className="text-xs text-slate-400 font-semibold uppercase">{event.status}</span>
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{event.title}</h1>
        </div>

        <div className="flex items-center gap-2">
          <Link href={ROUTES.ORGANIZER.EDIT_EVENT(event.id)}>
            <Button variant="outline" size="sm">
              <Edit className="mr-1.5 h-4 w-4" /> Edit Event
            </Button>
          </Link>
          <Link href={ROUTES.ORGANIZER.EVENT_APPLICATIONS(event.id)}>
            <Button size="sm">
              <FileCheck2 className="mr-1.5 h-4 w-4" /> Review Applications ({applications.length})
            </Button>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-indigo-100 p-3 text-indigo-600 dark:bg-indigo-950 dark:text-indigo-400">
              <FileCheck2 className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Total Applications</p>
              <h3 className="text-2xl font-bold text-slate-900 dark:text-white">{applications.length}</h3>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-emerald-100 p-3 text-emerald-600 dark:bg-emerald-950 dark:text-emerald-400">
              <Users className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Accepted Volunteers</p>
              <h3 className="text-2xl font-bold text-slate-900 dark:text-white">{accepted}</h3>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-5 flex items-center gap-4">
            <div className="rounded-xl bg-amber-100 p-3 text-amber-600 dark:bg-amber-950 dark:text-amber-400">
              <Calendar className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs text-slate-400">Pending Review</p>
              <h3 className="text-2xl font-bold text-slate-900 dark:text-white">{pending}</h3>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

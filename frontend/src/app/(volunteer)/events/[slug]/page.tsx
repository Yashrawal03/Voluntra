"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { toast } from "sonner";
import {
  Calendar,
  MapPin,
  ArrowLeft,
  Building2,
  } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { Spinner } from "@/components/ui/spinner";
import { ROUTES } from "@/config/routes";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { formatDate } from "@/lib/formatters";

export default function EventDetailsPage() {
  const params = useParams();
  const router = useRouter();
  const slug = (params.slug as string) || "";

  const [selectedRole, setSelectedRole] = useState<string>("");
  const [motivation, setMotivation] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [showModal, setShowModal] = useState(false);

  const { data: event, isLoading, error } = useQuery({
    queryKey: ["volunteer-event-details", slug],
    queryFn: () => volunteerService.getEventById(slug),
    enabled: !!slug,
  });

  const handleApplySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!event) return;

    setSubmitting(true);
    try {
      await volunteerService.applyToEvent({
        event_id: event.id,
        role_id: selectedRole || event.roles?.[0]?.id || "",
        motivation_statement: motivation,
      });

      toast.success("Application submitted successfully!");
      setShowModal(false);
      router.push(ROUTES.VOLUNTEER.APPLICATIONS);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Failed to submit application";
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  if (isLoading) {
    return <div className="py-20 text-center"><Spinner size="lg" /></div>;
  }

  if (error || !event) {
    return (
      <div className="py-20 text-center space-y-4">
        <h2 className="text-xl font-bold">Event Not Found</h2>
        <p className="text-xs text-slate-500">The event you are looking for does not exist or has been removed.</p>
        <Button onClick={() => router.push(ROUTES.VOLUNTEER.EVENTS)}>Back to Events</Button>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Top Navigation */}
      <button
        onClick={() => router.back()}
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-900 dark:hover:text-white transition-colors"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Browse
      </button>

      {/* Hero Cover Header */}
      <div className="relative overflow-hidden rounded-3xl bg-slate-900 text-white p-6 sm:p-10 shadow-2xl">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 relative z-10">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Badge variant="default" className="bg-indigo-600 text-white capitalize text-xs">
                {event.category}
              </Badge>
              <span className="text-xs text-slate-300">
                Created by <span className="font-semibold text-white">{event.organizer?.full_name || "Verified Organizer"}</span>
              </span>
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight">
              {event.title}
            </h1>
            <div className="mt-4 flex flex-wrap items-center gap-6 text-xs text-slate-300">
              <div className="flex items-center gap-1.5">
                <Calendar className="h-4 w-4 text-indigo-400" /> {formatDate(event.start_time)}
              </div>
              <div className="flex items-center gap-1.5">
                <MapPin className="h-4 w-4 text-emerald-400" /> {event.location_name || "Virtual / Remote"}
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Button
              onClick={() => setShowModal(true)}
              size="lg"
              className="bg-indigo-600 hover:bg-indigo-500 text-white font-bold shadow-lg shadow-indigo-600/30 px-8"
            >
              Apply For Event
            </Button>
          </div>
        </div>
      </div>

      {/* Main Details Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left 2 Cols: Description & Roles */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardContent className="p-6 space-y-4">
              <h3 className="text-base font-bold text-slate-900 dark:text-white">About the Event</h3>
              <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed whitespace-pre-line">
                {event.description}
              </p>

              {event.skills_required && event.skills_required.length > 0 && (
                <div className="pt-4 border-t border-slate-100 dark:border-slate-800">
                  <h4 className="text-xs font-bold text-slate-900 dark:text-white mb-2">Required Skills</h4>
                  <div className="flex flex-wrap gap-2">
                    {event.skills_required.map((skill, idx) => (
                      <span key={idx} className="rounded-lg bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Event Roles List */}
          {event.roles && event.roles.length > 0 && (
            <Card>
              <CardContent className="p-6">
                <h3 className="text-base font-bold text-slate-900 dark:text-white mb-4">Available Volunteer Roles</h3>
                <div className="space-y-3">
                  {event.roles.map((role) => (
                    <div
                      key={role.id}
                      onClick={() => setSelectedRole(role.id)}
                      className={`p-4 rounded-xl border transition-all cursor-pointer ${
                        selectedRole === role.id
                          ? "border-indigo-600 bg-indigo-50/50 dark:border-indigo-500 dark:bg-indigo-950/40"
                          : "border-slate-200 dark:border-slate-800 hover:border-slate-300"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <h4 className="text-sm font-bold text-slate-900 dark:text-white">{role.role_title}</h4>
                        <span className="text-xs font-semibold text-indigo-600 dark:text-indigo-400">
                          {role.slots_total} slots
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-500">{role.description}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Right 1 Col: Organizer Sidebar */}
        <div className="space-y-6">
          <Card>
            <CardContent className="p-6 space-y-4">
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">Organizer Information</h3>
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-500 to-purple-500 text-white font-bold text-sm">
                  <Building2 className="h-5 w-5" />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                    {event.organizer?.full_name || "Voluntra Community Team"}
                  </h4>
                  <p className="text-xs text-slate-400">{event.organizer?.email}</p>
                </div>
              </div>

              <Button
                onClick={() => setShowModal(true)}
                className="w-full text-xs font-bold mt-2"
              >
                Apply Now
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Application Form Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900 space-y-4">
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">Submit Application</h3>
            <p className="text-xs text-slate-500">
              Applying for: <span className="font-bold text-slate-900 dark:text-white">{event.title}</span>
            </p>

            <form onSubmit={handleApplySubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Motivation Statement (Optional)
                </label>
                <Textarea
                  placeholder="Share why you are interested in volunteering for this drive..."
                  value={motivation}
                  onChange={(e) => setMotivation(e.target.value)}
                  rows={4}
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-2">
                <Button type="button" variant="outline" size="sm" onClick={() => setShowModal(false)}>
                  Cancel
                </Button>
                <Button type="submit" size="sm" disabled={submitting}>
                  {submitting ? <Spinner size="sm" className="mr-1.5" /> : null}
                  Confirm & Submit
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

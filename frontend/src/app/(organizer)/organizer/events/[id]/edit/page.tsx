"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { toast } from "sonner";
import { ArrowLeft, Save } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select } from "@/components/ui/select";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { ROUTES } from "@/config/routes";
import { organizerService } from "@/features/organizer/services/organizer.service";

export default function EditEventPage() {
  const params = useParams();

  const id = (params.id as string) || "";

  const { data: event, isLoading } = useQuery({
    queryKey: ["organizer-edit-event", id],
    queryFn: () => organizerService.getEventById(id),
    enabled: !!id,
  });

  if (isLoading) {
    return <div className="py-20 text-center"><Spinner size="lg" /></div>;
  }

  if (!event) {
    return <div className="py-20 text-center text-sm text-slate-500">Event not found.</div>;
  }

  return <EditEventForm event={event} id={id} />;
}

function EditEventForm({ event, id }: { event: { title?: string, category?: string, description?: string, location_name?: string }, id: string }) {
  const router = useRouter();
  
  const [title, setTitle] = useState(event.title || "");
  const [category, setCategory] = useState(event.category || "environment");
  const [description, setDescription] = useState(event.description || "");
  const [locationName, setLocationName] = useState(event.location_name || "");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await organizerService.updateEvent(id, {
        title,
        category,
        description,
        location_name: locationName,
      });
      toast.success("Event details updated successfully!");
      router.push(ROUTES.ORGANIZER.EVENTS);
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(error.response?.data?.error?.message || "Failed to update event");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <button
        onClick={() => router.back()}
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-900 dark:hover:text-white transition-colors"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Managed Events
      </button>

      <PageHeader
        title={`Edit Event: ${event.title || ""}`}
        description="Update event parameters, description, and status."
      />

      <Card>
        <CardContent className="p-6 sm:p-8">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Event Title
              </label>
              <Input value={title} onChange={(e) => setTitle(e.target.value)} />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Category
                </label>
                <Select value={category} onChange={(e) => setCategory(e.target.value)}>
                  <option value="environment">Environment</option>
                  <option value="education">Education</option>
                  <option value="healthcare">Healthcare</option>
                  <option value="community">Community</option>
                  <option value="disaster">Disaster Relief</option>
                </Select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Location Name
                </label>
                <Input value={locationName} onChange={(e) => setLocationName(e.target.value)} />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Description
              </label>
              <Textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={6} />
            </div>

            <Button type="submit" disabled={submitting} className="font-semibold">
              {submitting ? <Spinner size="sm" className="mr-2" /> : <Save className="mr-2 h-4 w-4" />}
              Save Event Changes
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}

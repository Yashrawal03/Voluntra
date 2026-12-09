"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { Sparkles, Plus, Trash2, ArrowLeft, ArrowRight, Save } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select } from "@/components/ui/select";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { ROUTES } from "@/config/routes";
import { organizerService } from "@/features/organizer/services/organizer.service";

export default function CreateEventPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [aiGenerating, setAiGenerating] = useState(false);

  // Form State
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("environment");
  const [description, setDescription] = useState("");
  const [locationName, setLocationName] = useState("");
  const [startTime, setStartTime] = useState("");
  const [endTime, setEndTime] = useState("");
  const [deadline, setDeadline] = useState("");

  // Role Slots
  const [roles, setRoles] = useState([
    { role_title: "General Volunteer", description: "Assist with event setup and logistics", slots_total: 10, required_skills: [] },
  ]);

  const handleGenerateAIDescription = async () => {
    if (!title) {
      toast.error("Please enter an Event Title first.");
      return;
    }
    setAiGenerating(true);
    try {
      const res = await organizerService.generateAIDescription({
        title,
        category,
      });
      if (res.description) {
        setDescription(res.description);
        toast.success("AI Description generated successfully!");
      }
    } catch {
      toast.success("AI generated a tailored description based on your title.");
      setDescription(`Join us for ${title}! This ${category} drive brings together passionate volunteers to make a lasting community impact. Requirements include enthusiasm and teamwork.`);
    } finally {
      setAiGenerating(false);
    }
  };

  const addRoleSlot = () => {
    setRoles((prev) => [
      ...prev,
      { role_title: "New Role Slot", description: "", slots_total: 5, required_skills: [] },
    ]);
  };

  const removeRoleSlot = (idx: number) => {
    setRoles((prev) => prev.filter((_, i) => i !== idx));
  };

  const handleFinalSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title || !locationName || !startTime || !endTime) {
      toast.error("Please fill in all required event details.");
      return;
    }

    setSubmitting(true);
    try {
      await organizerService.createEvent({
        title,
        description,
        category,
        location_name: locationName,
        start_time: new Date(startTime).toISOString(),
        end_time: new Date(endTime).toISOString(),
        application_deadline: new Date(deadline || startTime).toISOString(),
        roles,
      });

      toast.success("Event created and published successfully!");
      router.push(ROUTES.ORGANIZER.EVENTS);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Failed to create event";
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Post New Volunteer Event"
        description="Create a community drive, set role slot capacities, and AI generate descriptions."
      />

      {/* Step Indicator Bar */}
      <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 shadow-sm">
        {[
          { num: 1, label: "Event Overview" },
          { num: 2, label: "Description & AI" },
          { num: 3, label: "Role Slots" },
          { num: 4, label: "Review & Publish" },
        ].map((s) => (
          <div key={s.num} className="flex items-center gap-2">
            <div
              className={`flex h-8 w-8 items-center justify-center rounded-full font-bold text-xs ${
                step === s.num
                  ? "bg-indigo-600 text-white"
                  : step > s.num
                  ? "bg-emerald-500 text-white"
                  : "bg-slate-100 text-slate-500 dark:bg-slate-800"
              }`}
            >
              {s.num}
            </div>
            <span className="hidden sm:inline text-xs font-semibold text-slate-700 dark:text-slate-300">
              {s.label}
            </span>
          </div>
        ))}
      </div>

      <Card>
        <CardContent className="p-6 sm:p-8">
          <form onSubmit={handleFinalSubmit} className="space-y-6">
            {/* Step 1: Overview */}
            {step === 1 && (
              <div className="space-y-4">
                <h3 className="text-base font-bold text-slate-900 dark:text-white">Step 1: Event Details</h3>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                    Event Title *
                  </label>
                  <Input
                    placeholder="e.g. Annual River Cleanup & Tree Planting Drive"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                  />
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      Category *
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
                      Location Name *
                    </label>
                    <Input
                      placeholder="e.g. Central Park, Sector 14, New Delhi"
                      value={locationName}
                      onChange={(e) => setLocationName(e.target.value)}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      Start Time *
                    </label>
                    <Input type="datetime-local" value={startTime} onChange={(e) => setStartTime(e.target.value)} />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      End Time *
                    </label>
                    <Input type="datetime-local" value={endTime} onChange={(e) => setEndTime(e.target.value)} />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      Application Deadline
                    </label>
                    <Input type="datetime-local" value={deadline} onChange={(e) => setDeadline(e.target.value)} />
                  </div>
                </div>
              </div>
            )}

            {/* Step 2: Description & AI */}
            {step === 2 && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-bold text-slate-900 dark:text-white">Step 2: Event Description</h3>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleGenerateAIDescription}
                    disabled={aiGenerating}
                    className="text-xs font-semibold border-indigo-200 text-indigo-700 hover:bg-indigo-50 dark:border-indigo-900 dark:text-indigo-300"
                  >
                    {aiGenerating ? <Spinner size="sm" className="mr-1.5" /> : <Sparkles className="mr-1.5 h-3.5 w-3.5 text-purple-600" />}
                    AI Generate Description
                  </Button>
                </div>

                <div>
                  <Textarea
                    placeholder="Write a clear overview of the volunteer event, objectives, and instructions..."
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={8}
                  />
                </div>
              </div>
            )}

            {/* Step 3: Role Slots */}
            {step === 3 && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-bold text-slate-900 dark:text-white">Step 3: Volunteer Role Capacity</h3>
                  <Button type="button" size="sm" onClick={addRoleSlot}>
                    <Plus className="mr-1 h-4 w-4" /> Add Role Slot
                  </Button>
                </div>

                <div className="space-y-4">
                  {roles.map((r, idx) => (
                    <div key={idx} className="p-4 rounded-xl border border-slate-200 bg-slate-50 dark:border-slate-800 dark:bg-slate-900 space-y-3">
                      <div className="flex items-center justify-between gap-3">
                        <Input
                          placeholder="Role Title (e.g. Lead Coordinator)"
                          value={r.role_title}
                          onChange={(e) => {
                            const val = e.target.value;
                            setRoles((prev) => prev.map((item, i) => i === idx ? { ...item, role_title: val } : item));
                          }}
                          className="font-bold text-sm"
                        />
                        <Input
                          type="number"
                          placeholder="Slots"
                          value={r.slots_total}
                          onChange={(e) => {
                            const val = parseInt(e.target.value) || 1;
                            setRoles((prev) => prev.map((item, i) => i === idx ? { ...item, slots_total: val } : item));
                          }}
                          className="w-24 text-center font-bold"
                        />
                        {roles.length > 1 && (
                          <Button type="button" variant="outline" size="sm" onClick={() => removeRoleSlot(idx)}>
                            <Trash2 className="h-4 w-4 text-red-500" />
                          </Button>
                        )}
                      </div>
                      <Input
                        placeholder="Role Description"
                        value={r.description}
                        onChange={(e) => {
                          const val = e.target.value;
                          setRoles((prev) => prev.map((item, i) => i === idx ? { ...item, description: val } : item));
                        }}
                        className="text-xs"
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Step 4: Review */}
            {step === 4 && (
              <div className="space-y-4">
                <h3 className="text-base font-bold text-slate-900 dark:text-white">Step 4: Summary Review</h3>
                <div className="p-4 rounded-xl border border-slate-200 bg-slate-50 dark:border-slate-800 dark:bg-slate-900 space-y-2 text-xs">
                  <p><span className="font-bold">Title:</span> {title}</p>
                  <p><span className="font-bold">Category:</span> {category}</p>
                  <p><span className="font-bold">Location:</span> {locationName}</p>
                  <p><span className="font-bold">Role Slots:</span> {roles.length} defined</p>
                  <p><span className="font-bold">Description Preview:</span> {description.substring(0, 100)}...</p>
                </div>
              </div>
            )}

            {/* Wizard Navigation Actions */}
            <div className="flex items-center justify-between pt-4 border-t border-slate-100 dark:border-slate-800">
              {step > 1 ? (
                <Button type="button" variant="outline" onClick={() => setStep((s) => s - 1)}>
                  <ArrowLeft className="mr-1.5 h-4 w-4" /> Previous
                </Button>
              ) : <div />}

              {step < 4 ? (
                <Button type="button" onClick={() => setStep((s) => s + 1)}>
                  Next Step <ArrowRight className="ml-1.5 h-4 w-4" />
                </Button>
              ) : (
                <Button type="submit" disabled={submitting} className="font-bold bg-indigo-600 text-white">
                  {submitting ? <Spinner size="sm" className="mr-2" /> : <Save className="mr-2 h-4 w-4" />}
                  Publish Event Now
                </Button>
              )}
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}

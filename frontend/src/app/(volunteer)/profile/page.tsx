"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { ShieldCheck, Save } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { useAuthStore } from "@/stores/use-auth-store";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";

export default function VolunteerProfilePage() {
  const user = useAuthStore((state) => state.user);
  const updateUser = useAuthStore((state) => state.updateUser);

  const [loading, setLoading] = useState(false);

  const { register, handleSubmit } = useForm({
    defaultValues: {
      full_name: user?.full_name || "",
      phone: user?.phone || "",
      bio: user?.bio || "",
      skills: user?.skills ? user.skills.join(", ") : "",
    },
  });

  const onSubmit = async (data: { full_name: string, phone: string, bio: string, skills: string }) => {
    setLoading(true);
    try {
      const skillsArray = data.skills
        ? (data.skills as string).split(",").map((s) => s.trim()).filter(Boolean)
        : [];

      const updated = await volunteerService.updateProfile({
        full_name: data.full_name,
        phone: data.phone,
        bio: data.bio,
        skills: skillsArray,
      });

      updateUser(updated);
      toast.success("Profile updated successfully!");
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(error.response?.data?.error?.message || "Failed to update profile");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Volunteer Profile"
        description="Manage your public volunteer information, skills, and contact details."
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column: Avatar Profile Card */}
        <Card className="lg:col-span-1">
          <CardContent className="p-6 text-center space-y-4">
            <div className="mx-auto flex h-24 w-24 items-center justify-center rounded-3xl bg-gradient-to-tr from-indigo-600 to-purple-600 text-white text-3xl font-extrabold shadow-xl">
              {user?.full_name ? user.full_name.charAt(0).toUpperCase() : "V"}
            </div>

            <div>
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">{user?.full_name}</h3>
              <p className="text-xs text-slate-400">{user?.email}</p>
            </div>

            <div className="pt-2 flex justify-center">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">
                <ShieldCheck className="h-4 w-4" /> VERIFIED VOLUNTEER
              </span>
            </div>

            <div className="border-t border-slate-100 dark:border-slate-800 pt-4 text-xs text-slate-500 space-y-2">
              <div className="flex justify-between">
                <span>Trust Score:</span>
                <span className="font-bold text-indigo-600">{user?.trust_score ?? 100} / 100</span>
              </div>
              <div className="flex justify-between">
                <span>Role:</span>
                <span className="font-bold capitalize">{user?.role}</span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Right Column: Edit Profile Form */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-lg font-bold">Personal Information</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Full Name
                </label>
                <Input {...register("full_name")} />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Phone Number
                </label>
                <Input {...register("phone")} />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Skills (comma separated)
                </label>
                <Input placeholder="e.g. Teaching, Event Coordination, First Aid" {...register("skills")} />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Bio / Statement
                </label>
                <Textarea placeholder="Share your motivation and volunteering background..." rows={4} {...register("bio")} />
              </div>

              <Button type="submit" disabled={loading} className="font-semibold">
                {loading ? <Spinner size="sm" className="mr-2" /> : <Save className="mr-2 h-4 w-4" />}
                Save Changes
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

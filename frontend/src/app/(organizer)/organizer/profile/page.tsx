"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { Building2, Save, ShieldCheck } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { useAuthStore } from "@/stores/use-auth-store";
import { organizerService } from "@/features/organizer/services/organizer.service";

export default function OrganizationProfilePage() {
  const user = useAuthStore((state) => state.user);
  const updateUser = useAuthStore((state) => state.updateUser);

  const [loading, setLoading] = useState(false);

  const { register, handleSubmit } = useForm({
    defaultValues: {
      full_name: user?.full_name || "",
      phone: user?.phone || "",
      bio: user?.bio || "",
    },
  });

  const onSubmit = async (data: { full_name: string, phone: string, bio: string }) => {
    setLoading(true);
    try {
      const updated = await organizerService.updateProfile({
        full_name: data.full_name,
        phone: data.phone,
        bio: data.bio,
      });

      updateUser(updated);
      toast.success("Organization profile updated successfully!");
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(error.response?.data?.error?.message || "Failed to update profile");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Organization Profile"
        description="Manage organization details, contact information, and public bio."
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <Card className="lg:col-span-1">
          <CardContent className="p-6 text-center space-y-4">
            <div className="mx-auto flex h-24 w-24 items-center justify-center rounded-3xl bg-gradient-to-tr from-purple-600 to-indigo-600 text-white text-3xl font-extrabold shadow-xl">
              <Building2 className="h-12 w-12" />
            </div>

            <div>
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">{user?.full_name}</h3>
              <p className="text-xs text-slate-400">{user?.email}</p>
            </div>

            <div className="pt-2 flex justify-center">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1 text-xs font-bold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
                <ShieldCheck className="h-4 w-4" /> VERIFIED ORGANIZER
              </span>
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-lg font-bold">Organization Details</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Organization / Full Name
                </label>
                <Input {...register("full_name")} />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Contact Phone
                </label>
                <Input {...register("phone")} />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Organization Bio / Mission
                </label>
                <Textarea placeholder="Share your organization's mission and community impact goals..." rows={4} {...register("bio")} />
              </div>

              <Button type="submit" disabled={loading} className="font-semibold">
                {loading ? <Spinner size="sm" className="mr-2" /> : <Save className="mr-2 h-4 w-4" />}
                Save Organization Profile
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

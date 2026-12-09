"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";
import { ShieldAlert, Mail, Lock, KeyRound } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { GuestGuard } from "@/components/guards/guest-guard";
import { ROUTES } from "@/config/routes";
import { authService } from "@/features/auth/services/auth.service";
import { adminLoginSchema, AdminLoginFormData } from "@/features/auth/schemas/auth.schemas";

export default function AdminLoginPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<AdminLoginFormData>({
    resolver: zodResolver(adminLoginSchema),
  });

  const onSubmit = async (data: AdminLoginFormData) => {
    setLoading(true);
    try {
      const user = await authService.adminLogin(data);
      toast.success(`Admin Authentication Successful. Welcome ${user.full_name}!`);
      router.replace(ROUTES.ADMIN.DASHBOARD);
    } catch (err: unknown) {
      const axiosError = err as { response?: { status?: number, data?: { error?: { message?: string }, message?: string } } };
      if (axiosError.response?.status === 403) {
        toast.error("Access Denied: Account is not an authorized Administrator.");
      } else {
        const msg =
          axiosError.response?.data?.error?.message ||
          axiosError.response?.data?.message ||
          "Invalid admin credentials";
        toast.error(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <GuestGuard>
      <div className="flex min-h-screen items-center justify-center bg-slate-950 p-6 selection:bg-red-500 selection:text-white">
        <div className="w-full max-w-md space-y-6">
          {/* Top Security Header */}
          <div className="text-center">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-red-600/20 text-red-500 border border-red-500/30 shadow-lg shadow-red-500/10 mb-4">
              <ShieldAlert className="h-7 w-7" />
            </div>
            <h1 className="text-2xl font-black tracking-tight text-white sm:text-3xl">
              Admin Control Suite
            </h1>
            <p className="mt-1 text-xs text-slate-400">
              Authorized Voluntra Administration Personnel Only
            </p>
          </div>

          {/* Form Card */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-8 shadow-2xl backdrop-blur-xl">
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                  Admin Email Address
                </label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                  <Input
                    type="email"
                    placeholder="admin@voluntra.org"
                    className="pl-9 bg-slate-950 border-slate-800 text-white placeholder:text-slate-600 focus:ring-red-500"
                    {...register("email")}
                  />
                </div>
                {errors.email && (
                  <p className="mt-1 text-xs text-red-400">{errors.email.message}</p>
                )}
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                  Security Password
                </label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                  <Input
                    type="password"
                    placeholder="••••••••"
                    className="pl-9 bg-slate-950 border-slate-800 text-white placeholder:text-slate-600 focus:ring-red-500"
                    {...register("password")}
                  />
                </div>
                {errors.password && (
                  <p className="mt-1 text-xs text-red-400">{errors.password.message}</p>
                )}
              </div>

              <Button
                type="submit"
                disabled={loading}
                className="w-full mt-2 font-semibold bg-red-600 hover:bg-red-500 text-white shadow-lg shadow-red-600/20"
              >
                {loading ? <Spinner size="sm" className="mr-2 text-white" /> : <KeyRound className="mr-2 h-4 w-4" />}
                Authenticate Admin
              </Button>
            </form>
          </div>

          <div className="text-center text-xs text-slate-600">
            <Link href="/" className="hover:text-slate-400 transition-colors">
              ← Return to Voluntra Home
            </Link>
          </div>
        </div>
      </div>
    </GuestGuard>
  );
}

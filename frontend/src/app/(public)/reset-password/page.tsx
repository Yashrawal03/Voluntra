"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";
import { Lock, KeyRound } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { GuestGuard } from "@/components/guards/guest-guard";
import { AuthLayoutWrapper } from "@/components/layouts/auth-layout-wrapper";
import { ROUTES } from "@/config/routes";
import { authService } from "@/features/auth/services/auth.service";
import { resetPasswordSchema, ResetPasswordFormData } from "@/features/auth/schemas/auth.schemas";

export default function ResetPasswordPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get("token") || "";
  const [loading, setLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ResetPasswordFormData>({
    resolver: zodResolver(resetPasswordSchema),
  });

  const onSubmit = async (data: ResetPasswordFormData) => {
    if (!token) {
      toast.error("Invalid or missing password reset token.");
      return;
    }
    setLoading(true);
    try {
      await authService.resetPassword(token, data.password);
      toast.success("Password reset successfully! You can now log in.");
      router.push(ROUTES.AUTH.LOGIN);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || "Failed to reset password.";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <GuestGuard>
      <AuthLayoutWrapper
        title="Set new password"
        subtitle="Create a new secure password for your account"
      >
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              New Password
            </label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                type="password"
                placeholder="••••••••"
                className="pl-9"
                {...register("password")}
              />
            </div>
            {errors.password && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{errors.password.message}</p>
            )}
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Confirm New Password
            </label>
            <div className="relative">
              <Lock className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                type="password"
                placeholder="••••••••"
                className="pl-9"
                {...register("confirm_password")}
              />
            </div>
            {errors.confirm_password && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{errors.confirm_password.message}</p>
            )}
          </div>

          <Button type="submit" disabled={loading} className="w-full font-semibold">
            {loading ? <Spinner size="sm" className="mr-2 text-white" /> : <KeyRound className="mr-2 h-4 w-4" />}
            Reset Password
          </Button>

          <p className="text-center text-xs text-slate-500 dark:text-slate-400 pt-2">
            Back to{" "}
            <Link href={ROUTES.AUTH.LOGIN} className="font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
              Sign In
            </Link>
          </p>
        </form>
      </AuthLayoutWrapper>
    </GuestGuard>
  );
}

"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";
import { LogIn, Mail, Lock, AlertCircle, RotateCw } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { GuestGuard } from "@/components/guards/guest-guard";
import { AuthLayoutWrapper } from "@/components/layouts/auth-layout-wrapper";
import { ROUTES } from "@/config/routes";
import { authService } from "@/features/auth/services/auth.service";
import { loginSchema, LoginFormData } from "@/features/auth/schemas/auth.schemas";

export default function LoginPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [unverifiedEmail, setUnverifiedEmail] = useState<string | null>(null);
  const [resendLoading, setResendLoading] = useState(false);
  const [resendCooldown, setResendCooldown] = useState(0);

  const {
    register,
    handleSubmit,
    getValues,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  });

  // Cooldown timer for resending email
  useEffect(() => {
    if (resendCooldown > 0) {
      const timer = setTimeout(() => setResendCooldown(resendCooldown - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [resendCooldown]);

  const onSubmit = async (data: LoginFormData) => {
    setLoading(true);
    setUnverifiedEmail(null);
    try {
      const user = await authService.login(data);
      toast.success(`Welcome back, ${user.full_name}!`);

      if (user.role === "organizer") {
        router.replace(ROUTES.ORGANIZER.DASHBOARD);
      } else if (user.role === "admin") {
        router.replace(ROUTES.ADMIN.DASHBOARD);
      } else {
        router.replace(ROUTES.VOLUNTEER.DASHBOARD);
      }
    } catch (err: unknown) {
      const axiosError = err as { response?: { status?: number, data?: { error?: { message?: string, code?: string }, message?: string } } };
      const errCode = axiosError.response?.data?.error?.code;
      const status = axiosError.response?.status;
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Invalid credentials";

      if (errCode === "EMAIL_NOT_VERIFIED" || status === 403) {
        setUnverifiedEmail(data.email);
        toast.error("Please verify your email address before logging in.");
      } else {
        toast.error(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleResendEmail = async () => {
    const emailToResend = unverifiedEmail || getValues("email");
    if (!emailToResend || resendCooldown > 0) {
      toast.error("Please enter a valid email address.");
      return;
    }

    setResendLoading(true);
    try {
      await authService.resendVerificationEmail(emailToResend);
      toast.success(`Verification link sent to ${emailToResend}. Please check your inbox.`);
      setResendCooldown(60);
    } catch (err: unknown) {
      const axiosError = err as { response?: { status?: number, data?: { error?: { message?: string, code?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Failed to resend verification email.";
      toast.error(msg);
    } finally {
      setResendLoading(false);
    }
  };

  return (
    <GuestGuard>
      <AuthLayoutWrapper
        title="Welcome back"
        subtitle="Sign in to your Voluntra account to continue"
      >
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          {/* Unverified Email Warning Banner */}
          {unverifiedEmail && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-4 dark:border-red-900/50 dark:bg-red-950/30 text-left space-y-2">
              <div className="flex items-center gap-2 text-red-800 dark:text-red-300 font-bold text-xs">
                <AlertCircle className="h-4 w-4 shrink-0 text-red-600 dark:text-red-400" />
                <span>Email Verification Required</span>
              </div>
              <p className="text-xs text-red-700 dark:text-red-400 leading-normal">
                Your email address (<span className="font-semibold">{unverifiedEmail}</span>) has not been verified yet. Please check your inbox for the verification link.
              </p>
              <div className="pt-1">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={handleResendEmail}
                  disabled={resendLoading || resendCooldown > 0}
                  className="w-full text-xs border-red-300 text-red-800 hover:bg-red-100 dark:border-red-800 dark:text-red-300 dark:hover:bg-red-950 font-semibold"
                >
                  {resendLoading ? (
                    <Spinner size="sm" className="mr-2" />
                  ) : (
                    <RotateCw className="mr-1.5 h-3.5 w-3.5" />
                  )}
                  {resendCooldown > 0
                    ? `Resend Verification Link (${resendCooldown}s)`
                    : "Resend Verification Link"}
                </Button>
              </div>
            </div>
          )}

          {/* Email Field */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
              Email Address
            </label>
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                type="email"
                placeholder="name@example.com"
                className="pl-9"
                {...register("email")}
              />
            </div>
            {errors.email && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{errors.email.message}</p>
            )}
          </div>

          {/* Password Field */}
          <div>
            <div className="flex items-center justify-between mb-1.5">
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                Password
              </label>
              <Link
                href={ROUTES.AUTH.FORGOT_PASSWORD}
                className="text-xs font-medium text-indigo-600 hover:underline dark:text-indigo-400"
              >
                Forgot password?
              </Link>
            </div>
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

          {/* Submit Button */}
          <Button type="submit" disabled={loading} className="w-full mt-2 font-semibold">
            {loading ? <Spinner size="sm" className="mr-2 text-white" /> : <LogIn className="mr-2 h-4 w-4" />}
            Sign In
          </Button>

          {/* Footer Link */}
          <p className="text-center text-xs text-slate-500 dark:text-slate-400 pt-2">
            Don&apos;t have an account?{" "}
            <Link href={ROUTES.AUTH.REGISTER} className="font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
              Create an account
            </Link>
          </p>
        </form>
      </AuthLayoutWrapper>
    </GuestGuard>
  );
}

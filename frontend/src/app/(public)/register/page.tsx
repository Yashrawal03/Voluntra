"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { toast } from "sonner";
import {
  UserPlus,
  Mail,
  Lock,
  User,
  Phone,
  HeartHandshake,
  Building2,
  MailCheck,
  RotateCw,
  ArrowRight,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { GuestGuard } from "@/components/guards/guest-guard";
import { AuthLayoutWrapper } from "@/components/layouts/auth-layout-wrapper";
import { ROUTES } from "@/config/routes";
import { authService } from "@/features/auth/services/auth.service";
import { registerSchema, RegisterFormData } from "@/features/auth/schemas/auth.schemas";

export default function RegisterPage() {
  const [loading, setLoading] = useState(false);
  const [registeredEmail, setRegisteredEmail] = useState<string | null>(null);
  const [resendLoading, setResendLoading] = useState(false);
  const [resendCooldown, setResendCooldown] = useState(0);

  const {
    register,
    handleSubmit,
    setValue,
    control,
    formState: { errors },
  } = useForm<RegisterFormData>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      role: "volunteer",
    },
  });

  const selectedRole = useWatch({ control, name: "role" });

  // Cooldown timer for resending verification email
  useEffect(() => {
    if (resendCooldown > 0) {
      const timer = setTimeout(() => setResendCooldown(resendCooldown - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [resendCooldown]);

  const onSubmit = async (data: RegisterFormData) => {
    setLoading(true);
    try {
      await authService.register(data);
      setRegisteredEmail(data.email);
      toast.success("Account created! Verification email has been sent.");
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Registration failed";
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleResendEmail = async () => {
    if (!registeredEmail || resendCooldown > 0) return;
    setResendLoading(true);
    try {
      await authService.resendVerificationEmail(registeredEmail);
      toast.success("Verification email resent! Please check your inbox.");
      setResendCooldown(60);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Failed to resend email.";
      toast.error(msg);
    } finally {
      setResendLoading(false);
    }
  };

  if (registeredEmail) {
    return (
      <GuestGuard>
        <AuthLayoutWrapper
          title="Verify Your Email Address"
          subtitle="One last step before you can access your Voluntra account"
        >
          <div className="text-center py-4 space-y-6">
            <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-indigo-100 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
              <MailCheck className="h-8 w-8" />
            </div>

            <div className="space-y-2">
              <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                Check your inbox
              </h3>
              <p className="text-xs text-slate-600 dark:text-slate-300 max-w-sm mx-auto leading-relaxed">
                We sent a verification link to{" "}
                <span className="font-semibold text-slate-900 dark:text-white">{registeredEmail}</span>.
                Please verify your email address to log in and start using Voluntra.
              </p>
            </div>

            <div className="rounded-xl border border-amber-200/80 bg-amber-50/60 p-3.5 text-left dark:border-amber-900/40 dark:bg-amber-950/30">
              <p className="text-xs font-semibold text-amber-800 dark:text-amber-300">
                🔒 Security Notice
              </p>
              <p className="mt-1 text-[11px] text-amber-700 dark:text-amber-400 leading-normal">
                Login will be blocked until your email is verified. Check your spam or junk folder if you do not see the email within a few minutes.
              </p>
            </div>

            <div className="space-y-3 pt-2">
              <Button
                variant="outline"
                onClick={handleResendEmail}
                disabled={resendLoading || resendCooldown > 0}
                className="w-full text-xs font-semibold"
              >
                {resendLoading ? (
                  <Spinner size="sm" className="mr-2" />
                ) : (
                  <RotateCw className="mr-2 h-3.5 w-3.5" />
                )}
                {resendCooldown > 0
                  ? `Resend Verification Email (${resendCooldown}s)`
                  : "Resend Verification Email"}
              </Button>

              <Link href={ROUTES.AUTH.LOGIN}>
                <Button className="w-full text-xs font-semibold">
                  Go to Sign In <ArrowRight className="ml-2 h-4 w-4" />
                </Button>
              </Link>
            </div>
          </div>
        </AuthLayoutWrapper>
      </GuestGuard>
    );
  }

  return (
    <GuestGuard>
      <AuthLayoutWrapper
        title="Create your account"
        subtitle="Join Voluntra to start making an impact in your community"
      >
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          {/* Role Selection Tabs */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">
              I want to join as a
            </label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setValue("role", "volunteer")}
                className={`flex items-center justify-center gap-2 rounded-lg p-2.5 text-xs font-bold border transition-all ${
                  selectedRole === "volunteer"
                    ? "border-indigo-600 bg-indigo-50 text-indigo-700 dark:border-indigo-500 dark:bg-indigo-950/50 dark:text-indigo-300"
                    : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400"
                }`}
              >
                <HeartHandshake className="h-4 w-4" /> Volunteer
              </button>
              <button
                type="button"
                onClick={() => setValue("role", "organizer")}
                className={`flex items-center justify-center gap-2 rounded-lg p-2.5 text-xs font-bold border transition-all ${
                  selectedRole === "organizer"
                    ? "border-indigo-600 bg-indigo-50 text-indigo-700 dark:border-indigo-500 dark:bg-indigo-950/50 dark:text-indigo-300"
                    : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400"
                }`}
              >
                <Building2 className="h-4 w-4" /> Organizer
              </button>
            </div>
            {errors.role && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{errors.role.message}</p>
            )}
          </div>

          {/* Full Name */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Full Name
            </label>
            <div className="relative">
              <User className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                type="text"
                placeholder="John Doe"
                className="pl-9"
                {...register("full_name")}
              />
            </div>
            {errors.full_name && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{errors.full_name.message}</p>
            )}
          </div>

          {/* Email */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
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

          {/* Phone (Optional) */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Phone Number (Optional)
            </label>
            <div className="relative">
              <Phone className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <Input
                type="tel"
                placeholder="+91 98765 43210"
                className="pl-9"
                {...register("phone")}
              />
            </div>
            {errors.phone && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">{errors.phone.message}</p>
            )}
          </div>

          {/* Password */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Password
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

          {/* Confirm Password */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Confirm Password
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

          {/* Submit Button */}
          <Button type="submit" disabled={loading} className="w-full mt-2 font-semibold">
            {loading ? <Spinner size="sm" className="mr-2 text-white" /> : <UserPlus className="mr-2 h-4 w-4" />}
            Create Account
          </Button>

          {/* Footer Link */}
          <p className="text-center text-xs text-slate-500 dark:text-slate-400 pt-2">
            Already have an account?{" "}
            <Link href={ROUTES.AUTH.LOGIN} className="font-semibold text-indigo-600 hover:underline dark:text-indigo-400">
              Sign In
            </Link>
          </p>
        </form>
      </AuthLayoutWrapper>
    </GuestGuard>
  );
}

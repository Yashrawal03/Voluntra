"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { CheckCircle2, XCircle, Mail, RotateCw } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { AuthLayoutWrapper } from "@/components/layouts/auth-layout-wrapper";
import { ROUTES } from "@/config/routes";
import { authService } from "@/features/auth/services/auth.service";

export default function VerifyEmailPage() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") || "";

  const [loading, setLoading] = useState(!!token);
  const [success, setSuccess] = useState(false);
  const [errorMessage, setErrorMessage] = useState(token ? "" : "No verification token provided in URL.");

  const [resendEmailInput, setResendEmailInput] = useState("");
  const [resendLoading, setResendLoading] = useState(false);
  const [resendCooldown, setResendCooldown] = useState(0);

  useEffect(() => {
    if (!token) return;

    const runVerify = async () => {
      try {
        await authService.verifyEmail(token);
        setSuccess(true);
      } catch (err: unknown) {
        const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
        const msg =
          axiosError.response?.data?.error?.message ||
          axiosError.response?.data?.message ||
          "Invalid or expired verification token.";
        setErrorMessage(msg);
      } finally {
        setLoading(false);
      }
    };

    runVerify();
  }, [token]);

  useEffect(() => {
    if (resendCooldown > 0) {
      const timer = setTimeout(() => setResendCooldown(resendCooldown - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [resendCooldown]);

  const handleResend = async () => {
    if (!resendEmailInput) {
      toast.error("Please enter your email address to resend verification link.");
      return;
    }

    setResendLoading(true);
    try {
      await authService.resendVerificationEmail(resendEmailInput);
      toast.success("Verification link sent! Please check your inbox.");
      setResendCooldown(60);
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: { message?: string }, message?: string } } };
      const msg = axiosError.response?.data?.error?.message || axiosError.response?.data?.message || "Failed to resend email.";
      toast.error(msg);
    } finally {
      setResendLoading(false);
    }
  };

  return (
    <AuthLayoutWrapper
      title="Email Verification"
      subtitle="Verifying your Voluntra account credentials"
    >
      <div className="text-center py-6 space-y-4">
        {loading ? (
          <div className="space-y-4 py-8">
            <Spinner size="lg" className="mx-auto" />
            <p className="text-sm font-medium text-slate-500">Verifying your email token...</p>
          </div>
        ) : success ? (
          <div className="space-y-4">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-emerald-100 text-emerald-600 dark:bg-emerald-950/50 dark:text-emerald-400">
              <CheckCircle2 className="h-8 w-8" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">Email Verified!</h3>
            <p className="text-xs text-slate-500 max-w-xs mx-auto">
              Your account has been successfully verified. You can now log in and access all platform features.
            </p>
            <Link href={ROUTES.AUTH.LOGIN}>
              <Button className="w-full mt-4 font-semibold">Sign In Now</Button>
            </Link>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-red-100 text-red-600 dark:bg-red-950/50 dark:text-red-400">
              <XCircle className="h-8 w-8" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 dark:text-white">Verification Failed</h3>
            <p className="text-xs text-red-600 dark:text-red-400 max-w-xs mx-auto font-medium">
              {errorMessage}
            </p>

            <div className="pt-4 border-t border-slate-200 dark:border-slate-800 text-left space-y-3">
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                Need a new verification link?
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <Input
                  type="email"
                  placeholder="Enter your registered email"
                  value={resendEmailInput}
                  onChange={(e) => setResendEmailInput(e.target.value)}
                  className="pl-9 text-xs"
                />
              </div>
              <Button
                type="button"
                variant="outline"
                onClick={handleResend}
                disabled={resendLoading || resendCooldown > 0}
                className="w-full text-xs font-semibold"
              >
                {resendLoading ? (
                  <Spinner size="sm" className="mr-2" />
                ) : (
                  <RotateCw className="mr-1.5 h-3.5 w-3.5" />
                )}
                {resendCooldown > 0
                  ? `Resend Verification Email (${resendCooldown}s)`
                  : "Resend Verification Email"}
              </Button>
            </div>

            <Link href={ROUTES.AUTH.LOGIN} className="block pt-2">
              <Button variant="ghost" className="w-full text-xs">
                Back to Sign In
              </Button>
            </Link>
          </div>
        )}
      </div>
    </AuthLayoutWrapper>
  );
}

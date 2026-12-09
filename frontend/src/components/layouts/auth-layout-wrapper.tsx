"use client";

import Link from "next/link";
import { HeartHandshake, Sparkles, ShieldCheck } from "lucide-react";

export function AuthLayoutWrapper({
  children,
  title,
  subtitle,
}: {
  children: React.ReactNode;
  title: string;
  subtitle?: string;
}) {
  return (
    <div className="flex min-h-screen w-full bg-slate-50 dark:bg-slate-950 font-sans">
      {/* Left Glassmorphic Brand Banner (Hidden on Mobile) */}
      <div className="hidden lg:flex lg:w-1/2 flex-col justify-between p-12 bg-gradient-to-br from-indigo-900 via-indigo-950 to-purple-950 text-white relative overflow-hidden">
        {/* Background Glow */}
        <div className="pointer-events-none absolute -left-20 -top-20 h-96 w-96 rounded-full bg-indigo-500/20 blur-3xl" />
        <div className="pointer-events-none absolute -right-20 -bottom-20 h-96 w-96 rounded-full bg-purple-500/20 blur-3xl" />

        {/* Top Logo */}
        <Link href="/" className="flex items-center gap-2.5 z-10">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-500 to-purple-500 text-white shadow-lg">
            <HeartHandshake className="h-6 w-6" />
          </div>
          <span className="text-2xl font-bold tracking-tight text-white">Voluntra</span>
        </Link>

        {/* Middle Value Proposition */}
        <div className="z-10 max-w-lg my-auto">
          <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1 text-xs font-semibold backdrop-blur-md mb-6 text-indigo-200">
            <Sparkles className="h-3.5 w-3.5 text-amber-300" /> India&apos;s AI Volunteering Suite
          </div>
          <h2 className="text-4xl font-extrabold tracking-tight leading-tight">
            Empower your community with smart volunteering.
          </h2>
          <p className="mt-4 text-base text-indigo-200 leading-relaxed">
            AI skill matching, verifiable digital ID cards, and instant certificate issuance for volunteers, organizers, and institutions.
          </p>

          <div className="mt-8 flex items-center gap-6 text-xs text-indigo-300">
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-emerald-400" /> Verifiable PDF Credentials
            </div>
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-amber-300" /> AI Applicant Screening
            </div>
          </div>
        </div>

        {/* Bottom Copyright */}
        <div className="z-10 text-xs text-indigo-300/70">
          © {new Date().getFullYear()} Voluntra Platform Inc. All rights reserved.
        </div>
      </div>

      {/* Right Form Card Container */}
      <div className="flex w-full lg:w-1/2 flex-col justify-center items-center p-6 sm:p-12">
        <div className="w-full max-w-md space-y-6">
          {/* Mobile Logo Header */}
          <div className="flex lg:hidden items-center justify-center gap-2 mb-6">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 text-white">
              <HeartHandshake className="h-5 w-5" />
            </div>
            <span className="text-xl font-bold text-slate-900 dark:text-white">Voluntra</span>
          </div>

          <div className="text-center sm:text-left">
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              {title}
            </h1>
            {subtitle && (
              <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
                {subtitle}
              </p>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-xl dark:border-slate-800 dark:bg-slate-900">
            {children}
          </div>
        </div>
      </div>
    </div>
  );
}

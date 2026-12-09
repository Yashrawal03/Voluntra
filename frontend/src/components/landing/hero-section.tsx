"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Sparkles, ShieldCheck, Award, Users, Bot } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ROUTES } from "@/config/routes";

export function HeroSection() {
  return (
    <section className="relative overflow-hidden pt-12 pb-20 md:pt-20 md:pb-28">
      {/* Background Gradient Orbs */}
      <div className="pointer-events-none absolute left-1/2 top-0 -z-10 -translate-x-1/2 blur-3xl opacity-30 dark:opacity-20">
        <div className="h-[450px] w-[800px] bg-gradient-to-tr from-indigo-500 via-purple-500 to-pink-500 rounded-full" />
      </div>

      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col items-center text-center">
          {/* Top Pill Badge */}
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="inline-flex items-center gap-2 rounded-full border border-indigo-200 bg-indigo-50/80 px-3.5 py-1.5 text-xs font-semibold text-indigo-700 shadow-sm backdrop-blur-md dark:border-indigo-900/50 dark:bg-indigo-950/50 dark:text-indigo-300"
          >
            <Sparkles className="h-3.5 w-3.5 text-indigo-500 animate-pulse" />
            <span>Next-Gen AI Volunteer Management Platform</span>
          </motion.div>

          {/* Main Headline */}
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            className="mt-6 max-w-4xl text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-6xl md:text-7xl leading-[1.1]"
          >
            Empowering Communities Through{" "}
            <span className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 bg-clip-text text-transparent">
              Smart AI Volunteering
            </span>
          </motion.h1>

          {/* Subheading */}
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="mt-6 max-w-2xl text-lg text-slate-600 dark:text-slate-300 sm:text-xl leading-relaxed"
          >
            Voluntra seamlessly connects passionate volunteers, organizers, and institutions with AI volunteer matching, automated certificates, and digital ID cards.
          </motion.p>

          {/* Action CTAs */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.3 }}
            className="mt-8 flex flex-col sm:flex-row gap-4 w-full sm:w-auto"
          >
            <Link href={ROUTES.AUTH.REGISTER}>
              <Button size="lg" className="w-full sm:w-auto text-base font-semibold bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 shadow-xl shadow-indigo-500/25 h-13 px-8 rounded-xl">
                Get Started Free <ArrowRight className="ml-2 h-5 w-5" />
              </Button>
            </Link>
            <a href="#how-it-works">
              <Button variant="outline" size="lg" className="w-full sm:w-auto text-base font-semibold h-13 px-8 rounded-xl border-slate-300 dark:border-slate-800">
                See How It Works
              </Button>
            </a>
          </motion.div>

          {/* Key Value Micro-Badges */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.6, delay: 0.4 }}
            className="mt-8 flex flex-wrap items-center justify-center gap-6 text-xs font-semibold text-slate-500 dark:text-slate-400"
          >
            <div className="flex items-center gap-1.5">
              <ShieldCheck className="h-4 w-4 text-emerald-500" /> Verified Credentials
            </div>
            <div className="flex items-center gap-1.5">
              <Bot className="h-4 w-4 text-indigo-500" /> AI Match Accuracy
            </div>
            <div className="flex items-center gap-1.5">
              <Award className="h-4 w-4 text-purple-500" /> Instant PDF Certificates
            </div>
          </motion.div>

          {/* Dashboard Glassmorphic Mockup Container */}
          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.5 }}
            className="relative mt-14 w-full max-w-5xl rounded-2xl border border-slate-200/80 bg-white/80 p-3 shadow-2xl backdrop-blur-xl dark:border-slate-800/80 dark:bg-slate-900/80"
          >
            {/* Top Window Dots Header */}
            <div className="flex items-center gap-2 px-3 py-2 border-b border-slate-200/60 dark:border-slate-800/60">
              <div className="h-3 w-3 rounded-full bg-red-400/80" />
              <div className="h-3 w-3 rounded-full bg-amber-400/80" />
              <div className="h-3 w-3 rounded-full bg-emerald-400/80" />
              <span className="ml-2 text-xs font-medium text-slate-400">Voluntra Command Suite</span>
            </div>

            {/* Dashboard Inner Visual */}
            <div className="relative overflow-hidden rounded-xl bg-gradient-to-b from-slate-50 to-slate-100 p-6 dark:from-slate-950 dark:to-slate-900">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-left">
                {/* Card 1 */}
                <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500">Active Volunteers</span>
                    <Users className="h-4 w-4 text-indigo-600" />
                  </div>
                  <div className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">12,840</div>
                  <span className="text-xs text-emerald-600 font-medium">+18% this month</span>
                </div>
                {/* Card 2 */}
                <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500">AI Match Precision</span>
                    <Bot className="h-4 w-4 text-purple-600" />
                  </div>
                  <div className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">98.4%</div>
                  <span className="text-xs text-purple-600 font-medium">Smart Role Fit Engine</span>
                </div>
                {/* Card 3 */}
                <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-slate-500">Certificates Issued</span>
                    <Award className="h-4 w-4 text-emerald-600" />
                  </div>
                  <div className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">8,520</div>
                  <span className="text-xs text-emerald-600 font-medium">Instant Verification</span>
                </div>
              </div>

              {/* Interactive Mock Banner Inside */}
              <div className="mt-4 rounded-xl border border-indigo-200/60 bg-indigo-500/10 p-4 text-left dark:border-indigo-900/50">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white font-bold">
                      AI
                    </div>
                    <div>
                      <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                        AI Event Assistant Active
                      </h4>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        Analyzing applicant skills against 4 event roles...
                      </p>
                    </div>
                  </div>
                  <div className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white shadow-sm">
                    Recommended: 14 Candidates
                  </div>
                </div>
              </div>
            </div>

            {/* Floating Glassmorphic Badges on Desktop */}
            <div className="hidden lg:block absolute -left-8 top-1/3 rounded-xl border border-white/40 bg-white/80 p-3 shadow-xl backdrop-blur-md dark:border-slate-800 dark:bg-slate-900/90 text-left">
              <div className="flex items-center gap-2.5">
                <div className="rounded-lg bg-emerald-100 p-2 text-emerald-600 dark:bg-emerald-950 dark:text-emerald-400">
                  <ShieldCheck className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-900 dark:text-white">Digital ID Card</p>
                  <p className="text-[10px] text-slate-500">QR Code Verified</p>
                </div>
              </div>
            </div>

            <div className="hidden lg:block absolute -right-8 bottom-1/4 rounded-xl border border-white/40 bg-white/80 p-3 shadow-xl backdrop-blur-md dark:border-slate-800 dark:bg-slate-900/90 text-left">
              <div className="flex items-center gap-2.5">
                <div className="rounded-lg bg-purple-100 p-2 text-purple-600 dark:bg-purple-950 dark:text-purple-400">
                  <Sparkles className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-900 dark:text-white">Smart Match: 98%</p>
                  <p className="text-[10px] text-slate-500">Clean Energy Drive</p>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}

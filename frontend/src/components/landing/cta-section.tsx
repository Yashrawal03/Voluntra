"use client";

import Link from "next/link";
import { ArrowRight, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ROUTES } from "@/config/routes";

export function CTASection() {
  return (
    <section className="py-16 md:py-24">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-600 via-indigo-700 to-purple-800 p-8 sm:p-12 md:p-16 text-center text-white shadow-2xl">
          {/* Background Glow Overlay */}
          <div className="pointer-events-none absolute -right-20 -top-20 h-80 w-80 rounded-full bg-pink-500/30 blur-3xl" />
          <div className="pointer-events-none absolute -left-20 -bottom-20 h-80 w-80 rounded-full bg-indigo-400/30 blur-3xl" />

          <div className="relative z-10 mx-auto max-w-3xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3.5 py-1 text-xs font-semibold backdrop-blur-md">
              <Sparkles className="h-3.5 w-3.5 text-amber-300" /> Start Your Social Impact Journey
            </span>

            <h2 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-5xl">
              Ready to Transform Volunteering in Your Community?
            </h2>

            <p className="mt-4 text-base sm:text-lg text-indigo-100 leading-relaxed">
              Join thousands of volunteers and top NGOs using Voluntra&apos;s AI matching, digital ID cards, and instant credential verification.
            </p>

            <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
              <Link href={ROUTES.AUTH.REGISTER}>
                <Button size="lg" className="w-full sm:w-auto text-base font-semibold bg-white text-indigo-900 hover:bg-slate-100 shadow-xl h-13 px-8 rounded-xl">
                  Create Free Account <ArrowRight className="ml-2 h-5 w-5 text-indigo-600" />
                </Button>
              </Link>
              <Link href={ROUTES.AUTH.LOGIN}>
                <Button variant="outline" size="lg" className="w-full sm:w-auto text-base font-semibold border-white/40 bg-white/10 text-white hover:bg-white/20 h-13 px-8 rounded-xl">
                  Sign In to Dashboard
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

"use client";

import { Building2, GraduationCap, Heart, Globe2, Landmark } from "lucide-react";

export function TrustedBySection() {
  const partners = [
    { name: "National Volunteer Corp", icon: Landmark },
    { name: "Global Green Alliance", icon: Globe2 },
    { name: "Youth Impact Network", icon: Heart },
    { name: "Apex Technical University", icon: GraduationCap },
    { name: "EcoServe Foundation", icon: Building2 },
  ];

  return (
    <section className="border-y border-slate-200/80 bg-slate-100/50 py-10 dark:border-slate-800/80 dark:bg-slate-900/40">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 text-center">
        <p className="text-xs font-semibold text-slate-500 uppercase tracking-widest dark:text-slate-400">
          Trusted by leading NGOs, Universities, and Community Foundations Across India
        </p>
        <div className="mt-6 flex flex-wrap items-center justify-center gap-8 md:gap-14 opacity-70 grayscale transition-all hover:grayscale-0">
          {partners.map((partner, idx) => {
            const Icon = partner.icon;
            return (
              <div key={idx} className="flex items-center gap-2 font-semibold text-slate-700 dark:text-slate-300">
                <Icon className="h-5 w-5 text-indigo-600 dark:text-indigo-400" />
                <span className="text-sm tracking-tight">{partner.name}</span>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

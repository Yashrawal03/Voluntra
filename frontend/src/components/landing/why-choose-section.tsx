"use client";

import { CheckCircle2, XCircle } from "lucide-react";

export function WhyChooseSection() {
  const comparisonList = [
    {
      feature: "Volunteer Matching",
      traditional: "Manual email sorting & spreadsheet tracking",
      voluntra: "AI precision skill & location matching algorithm",
    },
    {
      feature: "Volunteer Verification",
      traditional: "Paper ID checks at event gates",
      voluntra: "Digital ID Card with Instant QR Code Verification",
    },
    {
      feature: "Certificate Issuance",
      traditional: "Days of manual Word/Canva PDF generation",
      voluntra: "Automated, tamper-proof instant PDF certificate generation",
    },
    {
      feature: "Analytics & Reporting",
      traditional: "Fragmented Excel spreadsheets",
      voluntra: "Real-time interactive dashboard charts & CSV exporters",
    },
    {
      feature: "Assistant & Support",
      traditional: "Delayed manual email replies",
      voluntra: "Role-scoped 24/7 AI Chat Assistant",
    },
  ];

  return (
    <section id="about" className="py-20 md:py-28">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 uppercase tracking-widest">
            The Voluntra Advantage
          </h2>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-4xl">
            Why Modern Organizations Choose Voluntra
          </p>
          <p className="mt-4 max-w-2xl mx-auto text-base text-slate-600 dark:text-slate-300">
            Replace manual spreadsheets and delayed certificate printing with an all-in-one AI platform.
          </p>
        </div>

        {/* Comparison Table / Grid Card */}
        <div className="mt-12 overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-xl dark:border-slate-800 dark:bg-slate-900">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 dark:border-slate-800 dark:bg-slate-950">
                <th className="p-4 sm:p-6 text-sm font-bold text-slate-900 dark:text-white">Feature</th>
                <th className="p-4 sm:p-6 text-sm font-bold text-slate-400 dark:text-slate-500">Traditional Methods</th>
                <th className="p-4 sm:p-6 text-sm font-bold text-indigo-600 dark:text-indigo-400 bg-indigo-50/50 dark:bg-indigo-950/30">
                  Voluntra AI Platform
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800 text-sm">
              {comparisonList.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30 transition-colors">
                  <td className="p-4 sm:p-6 font-semibold text-slate-900 dark:text-white">{row.feature}</td>
                  <td className="p-4 sm:p-6 text-slate-500 dark:text-slate-400">
                    <div className="flex items-center gap-2">
                      <XCircle className="h-4 w-4 text-red-400 shrink-0" />
                      <span>{row.traditional}</span>
                    </div>
                  </td>
                  <td className="p-4 sm:p-6 font-semibold text-slate-900 dark:text-white bg-indigo-50/30 dark:bg-indigo-950/20">
                    <div className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0" />
                      <span>{row.voluntra}</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}

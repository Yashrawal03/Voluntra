"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { UserCheck, CalendarPlus, Bot, ShieldCheck, Award, BarChart2 } from "lucide-react";

export function HowItWorksSection() {
  const [activeTab, setActiveTab] = useState<"volunteer" | "organizer">("volunteer");

  const volunteerSteps = [
    {
      step: "01",
      icon: UserCheck,
      title: "Create Verified Profile",
      description: "Sign up as a volunteer, set your skills, interests, and availability to generate your Digital Volunteer ID.",
    },
    {
      step: "02",
      icon: Bot,
      title: "AI Skill-Based Matching",
      description: "Our AI engine scans platform events and recommends roles that align with your background and goals.",
    },
    {
      step: "03",
      icon: CalendarPlus,
      title: "One-Click Application",
      description: "Apply to events with custom motivation statements and track approval updates in real-time.",
    },
    {
      step: "04",
      icon: Award,
      title: "Earn Verified Credentials",
      description: "Complete volunteer hours and automatically unlock verifiable PDF certificates and badge upgrades.",
    },
  ];

  const organizerSteps = [
    {
      step: "01",
      icon: CalendarPlus,
      title: "Draft Events with AI",
      description: "Use AI description generation to create compelling volunteer opportunities with custom role slots.",
    },
    {
      step: "02",
      icon: Bot,
      title: "AI Applicant Screening",
      description: "Review volunteer applications sorted by AI match percentage scores for maximum turnout efficiency.",
    },
    {
      step: "03",
      icon: ShieldCheck,
      title: "Seamless Attendance Tracking",
      description: "Verify volunteer presence using Digital ID QR code scanner during event check-ins.",
    },
    {
      step: "04",
      icon: BarChart2,
      title: "Automated Impact Analytics",
      description: "Issue digital certificates in bulk and view high-level impact reports for your organization.",
    },
  ];

  const currentSteps = activeTab === "volunteer" ? volunteerSteps : organizerSteps;

  return (
    <section id="how-it-works" className="py-20 md:py-28 bg-slate-100/60 dark:bg-slate-900/40 border-y border-slate-200/80 dark:border-slate-800/80">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 uppercase tracking-widest">
            Streamlined Workflow
          </h2>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-4xl">
            How Voluntra Works
          </p>

          {/* Toggle Switcher */}
          <div className="mt-8 inline-flex rounded-xl bg-slate-200/80 p-1.5 dark:bg-slate-800">
            <button
              onClick={() => setActiveTab("volunteer")}
              className={`rounded-lg px-6 py-2 text-sm font-semibold transition-all ${
                activeTab === "volunteer"
                  ? "bg-white text-slate-900 shadow-sm dark:bg-slate-950 dark:text-white"
                  : "text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              For Volunteers
            </button>
            <button
              onClick={() => setActiveTab("organizer")}
              className={`rounded-lg px-6 py-2 text-sm font-semibold transition-all ${
                activeTab === "organizer"
                  ? "bg-white text-slate-900 shadow-sm dark:bg-slate-950 dark:text-white"
                  : "text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              }`}
            >
              For Organizers
            </button>
          </div>
        </div>

        {/* Steps Grid */}
        <div className="mt-14 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {currentSteps.map((item, idx) => {
            const Icon = item.icon;
            return (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: idx * 0.1 }}
                className="relative rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
              >
                <div className="flex items-center justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-100 text-indigo-600 font-bold dark:bg-indigo-950/60 dark:text-indigo-400">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="text-2xl font-black text-slate-300 dark:text-slate-700">
                    {item.step}
                  </span>
                </div>
                <h3 className="mt-4 text-base font-bold text-slate-900 dark:text-white">
                  {item.title}
                </h3>
                <p className="mt-2 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                  {item.description}
                </p>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

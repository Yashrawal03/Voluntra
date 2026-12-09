"use client";

import { motion } from "framer-motion";
import {
  Sparkles,
  Bot,
  QrCode,
  Award,
  BarChart3,
  MessageSquareCode,
  Users2,
  Sliders,
  BellRing,
} from "lucide-react";

export function FeaturesSection() {
  const features = [
    {
      icon: Sparkles,
      title: "AI Volunteer Matching",
      description:
        "Algorithms match volunteer skills, availability, and location to event role requirements with precision scoring.",
      color: "from-indigo-500 to-purple-500",
    },
    {
      icon: Bot,
      title: "AI Event Recommendations",
      description:
        "Personalized event suggestions tailored to volunteer history, preferences, and social impact goals.",
      color: "from-purple-500 to-pink-500",
    },
    {
      icon: QrCode,
      title: "Digital Volunteer ID Cards",
      description:
        "Every verified volunteer receives a digital ID card with a QR code for public verification.",
      color: "from-emerald-500 to-teal-500",
    },
    {
      icon: Award,
      title: "Instant PDF Certificates",
      description:
        "Automatically generated, tamper-proof certificates awarded immediately upon event completion.",
      color: "from-amber-500 to-orange-500",
    },
    {
      icon: BarChart3,
      title: "Real-Time Event Analytics",
      description:
        "Track total volunteer hours, turnout ratios, and impact metrics with dynamic charts and reports.",
      color: "from-blue-500 to-indigo-500",
    },
    {
      icon: MessageSquareCode,
      title: "Role-Scoped AI Chatbot",
      description:
        "Platform assistant tailored specifically for Volunteers, Organizers, and Admins with DB context integration.",
      color: "from-pink-500 to-rose-500",
    },
    {
      icon: Users2,
      title: "Organizer Command Studio",
      description:
        "Easily draft events, review applicant profiles, manage slot distribution, and issue certificates.",
      color: "from-teal-500 to-cyan-500",
    },
    {
      icon: Sliders,
      title: "Master Admin Suite",
      description:
        "Platform-wide moderation, user management, audit trails, and executive AI insights.",
      color: "from-indigo-600 to-blue-600",
    },
    {
      icon: BellRing,
      title: "Smart Notifications",
      description:
        "Keep volunteers and organizers updated on application statuses, event reminders, and badges.",
      color: "from-violet-500 to-purple-600",
    },
  ];

  return (
    <section id="features" className="py-20 md:py-28">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 uppercase tracking-widest">
            Enterprise Feature Suite
          </h2>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-4xl">
            Everything You Need to Scale Social Impact
          </p>
          <p className="mt-4 max-w-2xl mx-auto text-base text-slate-600 dark:text-slate-300">
            Powered by modern AI architecture, Voluntra simplifies volunteer recruitment, event coordination, and credential verification.
          </p>
        </div>

        <div className="mt-14 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, idx) => {
            const Icon = feature.icon;
            return (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: idx * 0.05 }}
                className="group relative rounded-2xl border border-slate-200 bg-white p-6 shadow-sm hover:shadow-xl hover:border-indigo-300 dark:border-slate-800 dark:bg-slate-900/60 dark:hover:border-indigo-800 transition-all duration-300"
              >
                <div
                  className={`inline-flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-tr ${feature.color} text-white shadow-md group-hover:scale-110 transition-transform`}
                >
                  <Icon className="h-6 w-6" />
                </div>
                <h3 className="mt-5 text-lg font-bold text-slate-900 dark:text-white">
                  {feature.title}
                </h3>
                <p className="mt-2 text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
                  {feature.description}
                </p>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

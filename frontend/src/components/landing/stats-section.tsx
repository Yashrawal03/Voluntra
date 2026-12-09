"use client";

import { motion } from "framer-motion";

export function StatsSection() {
  const stats = [
    { label: "Active Volunteers", value: "12,500+", change: "+24% YoY" },
    { label: "Events Successfully Hosted", value: "1,200+", change: "Across 45 Cities" },
    { label: "Certificates Issued", value: "8,500+", change: "100% Verifiable" },
    { label: "Volunteer Hours Served", value: "45,000+", change: "Social Impact Value" },
  ];

  return (
    <section className="py-16 bg-gradient-to-r from-indigo-600 via-indigo-700 to-purple-700 dark:from-indigo-900 dark:via-indigo-950 dark:to-purple-950 text-white">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
          {stats.map((stat, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
              className="flex flex-col items-center"
            >
              <span className="text-3xl sm:text-4xl md:text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white via-indigo-100 to-purple-100">
                {stat.value}
              </span>
              <span className="mt-2 text-sm font-semibold text-white/90">{stat.label}</span>
              <span className="mt-1 text-xs text-indigo-200 font-medium">{stat.change}</span>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

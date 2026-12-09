"use client";

import { motion } from "framer-motion";
import { Star } from "lucide-react";

export function TestimonialsSection() {
  const testimonials = [
    {
      name: "Priya Sharma",
      role: "Lead Event Organizer",
      org: "Green Earth Foundation",
      quote:
        "Voluntra's AI Volunteer Matching reduced our applicant screening time from 3 days to 10 minutes. The instant certificate issuance after events is a game changer!",
      stars: 5,
    },
    {
      name: "Rohan Varma",
      role: "Senior Volunteer",
      org: "Delhi Youth Council",
      quote:
        "Having a Digital Volunteer ID with a QR code makes verification effortless at events. I can showcase all my verified volunteering certificates on LinkedIn!",
      stars: 5,
    },
    {
      name: "Ananya Deshmukh",
      role: "Community Director",
      org: "Apex NGO Network",
      quote:
        "The AI Event Description Generator saves hours when organizing large clean-up drives. Voluntra has become the backbone of our community outreach.",
      stars: 5,
    },
  ];

  return (
    <section className="py-20 md:py-28 bg-slate-100/50 dark:bg-slate-900/40 border-y border-slate-200/80 dark:border-slate-800/80">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 uppercase tracking-widest">
            Community Feedback
          </h2>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-4xl">
            Loved by Organizers & Volunteers
          </p>
        </div>

        <div className="mt-14 grid grid-cols-1 md:grid-cols-3 gap-8">
          {testimonials.map((t, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
              className="relative rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center gap-1 text-amber-400">
                  {[...Array(t.stars)].map((_, i) => (
                    <Star key={i} className="h-4 w-4 fill-amber-400" />
                  ))}
                </div>
                <p className="mt-4 text-sm text-slate-600 dark:text-slate-300 italic leading-relaxed">
                  &quot;{t.quote}&quot;
                </p>
              </div>

              <div className="mt-6 flex items-center gap-3 pt-4 border-t border-slate-100 dark:border-slate-800">
                <div className="flex h-10 w-10 items-center justify-center rounded-full bg-gradient-to-tr from-indigo-500 to-purple-500 text-white font-bold text-sm">
                  {t.name.charAt(0)}
                </div>
                <div>
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">{t.name}</h4>
                  <p className="text-xs text-slate-500">{t.role} • {t.org}</p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

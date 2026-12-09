"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown } from "lucide-react";

export function FAQSection() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  const faqs = [
    {
      question: "How does the AI Volunteer Matching algorithm work?",
      answer:
        "Voluntra evaluates a volunteer's listed skills, location radius, past event ratings, and availability schedule against the event's required role criteria to generate a compatibility percentage score for organizers.",
    },
    {
      question: "Is the Digital Volunteer ID Card free for volunteers?",
      answer:
        "Yes! Every verified volunteer automatically unlocks a digital ID card complete with a unique QR code for instant event check-in and public verification.",
    },
    {
      question: "How are certificates generated and verified?",
      answer:
        "When an organizer marks a volunteer's application status as 'completed', Voluntra automatically compiles a PDF certificate with a unique certificate ID and verification link.",
    },
    {
      question: "Can NGOs and Universities manage multiple event organizers?",
      answer:
        "Absolutely. The Admin Panel and Organizer Studio support multi-tier RBAC for Admins, Event Leads, and Volunteers.",
    },
    {
      question: "Is there a limit on how many events an organizer can host?",
      answer:
        "Voluntra supports unlimited event creation, custom role slot allocations, and applicant screening.",
    },
  ];

  return (
    <section id="faq" className="py-20 md:py-28">
      <div className="mx-auto max-w-4xl px-4 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 uppercase tracking-widest">
            Got Questions?
          </h2>
          <p className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-4xl">
            Frequently Asked Questions
          </p>
        </div>

        <div className="mt-12 space-y-4">
          {faqs.map((faq, idx) => {
            const isOpen = openIndex === idx;
            return (
              <div
                key={idx}
                className="rounded-xl border border-slate-200 bg-white overflow-hidden dark:border-slate-800 dark:bg-slate-900"
              >
                <button
                  onClick={() => setOpenIndex(isOpen ? null : idx)}
                  className="flex w-full items-center justify-between p-5 text-left font-bold text-slate-900 dark:text-white hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors"
                >
                  <span>{faq.question}</span>
                  <ChevronDown
                    className={`h-5 w-5 text-slate-400 transition-transform duration-300 ${
                      isOpen ? "rotate-180 text-indigo-600" : ""
                    }`}
                  />
                </button>
                <AnimatePresence>
                  {isOpen && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: "auto", opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={{ duration: 0.3 }}
                      className="px-5 pb-5 text-sm text-slate-600 dark:text-slate-300 leading-relaxed border-t border-slate-100 dark:border-slate-800/60 pt-3"
                    >
                      {faq.answer}
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

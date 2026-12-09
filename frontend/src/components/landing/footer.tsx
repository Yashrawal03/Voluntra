"use client";

import Link from "next/link";
import { HeartHandshake, Globe, Share2, Mail } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ROUTES } from "@/config/routes";

export function LandingFooter() {
  return (
    <footer className="border-t border-slate-200 bg-slate-50 text-slate-600 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-14">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-10">
          {/* Column 1: Brand Info */}
          <div className="lg:col-span-2">
            <Link href="/" className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-500 to-purple-500 text-white shadow-md">
                <HeartHandshake className="h-5 w-5" />
              </div>
              <span className="text-xl font-bold tracking-tight text-slate-900 dark:text-white">Voluntra</span>
            </Link>
            <p className="mt-4 text-sm text-slate-500 dark:text-slate-400 max-w-sm leading-relaxed">
              India&apos;s AI-Powered Volunteer Management Platform connecting passionate volunteers with impactful community drives, NGOs, and digital credentials.
            </p>
            <div className="mt-6 flex items-center gap-3">
              <a href="#" className="rounded-lg p-2 bg-slate-200 text-slate-500 hover:bg-slate-300 hover:text-slate-900 dark:bg-slate-800 dark:text-slate-400 dark:hover:text-white transition-colors" aria-label="Website">
                <Globe className="h-4 w-4" />
              </a>
              <a href="#" className="rounded-lg p-2 bg-slate-200 text-slate-500 hover:bg-slate-300 hover:text-slate-900 dark:bg-slate-800 dark:text-slate-400 dark:hover:text-white transition-colors" aria-label="Social Share">
                <Share2 className="h-4 w-4" />
              </a>
              <a href="#" className="rounded-lg p-2 bg-slate-200 text-slate-500 hover:bg-slate-300 hover:text-slate-900 dark:bg-slate-800 dark:text-slate-400 dark:hover:text-white transition-colors" aria-label="Contact Mail">
                <Mail className="h-4 w-4" />
              </a>
            </div>
          </div>

          {/* Column 2: Platform */}
          <div>
            <h4 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">Platform</h4>
            <ul className="mt-4 space-y-2.5 text-sm text-slate-500 dark:text-slate-400">
              <li><a href="#features" className="hover:text-slate-900 dark:hover:text-white transition-colors">AI Skill Matching</a></li>
              <li><a href="#features" className="hover:text-slate-900 dark:hover:text-white transition-colors">Digital Volunteer ID</a></li>
              <li><a href="#features" className="hover:text-slate-900 dark:hover:text-white transition-colors">Instant PDF Certificates</a></li>
              <li><a href="#features" className="hover:text-slate-900 dark:hover:text-white transition-colors">Organizer Command Studio</a></li>
              <li><a href="#features" className="hover:text-slate-900 dark:hover:text-white transition-colors">Master Admin Suite</a></li>
            </ul>
          </div>

          {/* Column 3: Company */}
          <div>
            <h4 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">Company</h4>
            <ul className="mt-4 space-y-2.5 text-sm text-slate-500 dark:text-slate-400">
              <li><Link href={ROUTES.PUBLIC.ABOUT} className="hover:text-slate-900 dark:hover:text-white transition-colors">About Us</Link></li>
              <li><Link href={ROUTES.PUBLIC.FEATURES} className="hover:text-slate-900 dark:hover:text-white transition-colors">Features</Link></li>
              <li><Link href={ROUTES.PUBLIC.CONTACT} className="hover:text-slate-900 dark:hover:text-white transition-colors">Contact Support</Link></li>
              <li><Link href={ROUTES.PUBLIC.PRIVACY} className="hover:text-slate-900 dark:hover:text-white transition-colors">Privacy Policy</Link></li>
              <li><Link href={ROUTES.PUBLIC.TERMS} className="hover:text-slate-900 dark:hover:text-white transition-colors">Terms of Service</Link></li>
            </ul>
          </div>

          {/* Column 4: Newsletter */}
          <div>
            <h4 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">Stay Updated</h4>
            <p className="mt-4 text-xs text-slate-500 dark:text-slate-400">
              Subscribe to receive weekly volunteer drives and feature announcements.
            </p>
            <form onSubmit={(e) => e.preventDefault()} className="mt-4 space-y-2">
              <Input
                type="email"
                placeholder="Enter your email"
                className="h-9 bg-white border-slate-300 text-slate-900 placeholder:text-slate-400 focus:ring-indigo-500 text-xs dark:bg-slate-800 dark:border-slate-700 dark:text-white dark:placeholder:text-slate-500"
              />
              <Button size="sm" className="w-full bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold">
                Subscribe
              </Button>
            </form>
          </div>
        </div>

        <div className="mt-12 pt-6 border-t border-slate-200 dark:border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-400 dark:text-slate-500">
          <p>© {new Date().getFullYear()} Voluntra Platform Inc. All rights reserved.</p>
          <div className="flex items-center gap-6">
            <Link href={ROUTES.PUBLIC.PRIVACY} className="hover:text-slate-600 dark:hover:text-slate-400 transition-colors">Privacy</Link>
            <Link href={ROUTES.PUBLIC.TERMS} className="hover:text-slate-600 dark:hover:text-slate-400 transition-colors">Terms</Link>
            <Link href={ROUTES.PUBLIC.CONTACT} className="hover:text-slate-600 dark:hover:text-slate-400 transition-colors">Security</Link>
          </div>
        </div>
      </div>
    </footer>
  );
}

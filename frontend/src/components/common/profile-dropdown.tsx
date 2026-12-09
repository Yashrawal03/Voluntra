"use client";

import { useState } from "react";
import Link from "next/link";
import { User, Settings, LogOut, Shield, ChevronDown } from "lucide-react";

import { authService } from "@/features/auth/services/auth.service";
import { useAuthStore } from "@/stores/use-auth-store";

export function ProfileDropdown() {
  const [isOpen, setIsOpen] = useState(false);
  const user = useAuthStore((state) => state.user);

  if (!user) return null;

  const getProfilePath = () => {
    if (user.role === "admin") return "/admin/settings";
    if (user.role === "organizer") return "/organizer/profile";
    return "/profile";
  };

  const getSettingsPath = () => {
    if (user.role === "admin") return "/admin/settings";
    if (user.role === "organizer") return "/organizer/settings";
    return "/settings";
  };

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 rounded-xl p-1.5 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
      >
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-tr from-indigo-600 to-purple-600 text-white font-bold text-xs shadow-sm">
          {user.full_name ? user.full_name.charAt(0).toUpperCase() : "U"}
        </div>
        <div className="hidden md:flex flex-col text-left">
          <span className="text-xs font-bold text-slate-900 dark:text-white leading-tight">
            {user.full_name}
          </span>
          <span className="text-[10px] font-medium text-slate-500 capitalize">
            {user.role}
          </span>
        </div>
        <ChevronDown className="h-3.5 w-3.5 text-slate-400 hidden md:block" />
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2 w-56 rounded-2xl border border-slate-200 bg-white p-2 shadow-2xl dark:border-slate-800 dark:bg-slate-900 z-50">
          <div className="px-3 py-2 border-b border-slate-100 dark:border-slate-800 mb-1">
            <p className="text-xs font-bold text-slate-900 dark:text-white truncate">{user.full_name}</p>
            <p className="text-[11px] text-slate-500 truncate">{user.email}</p>
            <div className="mt-1.5 inline-flex items-center gap-1 rounded-md bg-indigo-50 px-2 py-0.5 text-[10px] font-bold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
              <Shield className="h-3 w-3" /> {user.role.toUpperCase()}
            </div>
          </div>

          <div className="space-y-0.5 text-xs font-medium text-slate-700 dark:text-slate-200">
            <Link
              href={getProfilePath()}
              onClick={() => setIsOpen(false)}
              className="flex items-center gap-2.5 rounded-xl px-3 py-2 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              <User className="h-4 w-4 text-slate-400" /> Profile Details
            </Link>

            <Link
              href={getSettingsPath()}
              onClick={() => setIsOpen(false)}
              className="flex items-center gap-2.5 rounded-xl px-3 py-2 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            >
              <Settings className="h-4 w-4 text-slate-400" /> Account Settings
            </Link>

            <button
              onClick={() => authService.logout()}
              className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-red-600 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-950/40 transition-colors mt-1 border-t border-slate-100 dark:border-slate-800 pt-2"
            >
              <LogOut className="h-4 w-4" /> Sign Out
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

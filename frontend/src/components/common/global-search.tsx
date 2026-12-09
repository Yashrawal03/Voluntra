"use client";

import { useState } from "react";
import { Search, Command, X } from "lucide-react";

import { Input } from "@/components/ui/input";

export function GlobalSearch() {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState("");

  return (
    <>
      {/* Trigger Button */}
      <button
        onClick={() => setIsOpen(true)}
        className="flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-100/80 px-3 py-1.5 text-xs text-slate-500 hover:bg-slate-200/80 dark:border-slate-800 dark:bg-slate-900/80 dark:text-slate-400 dark:hover:bg-slate-800 transition-colors w-44 lg:w-64"
      >
        <Search className="h-3.5 w-3.5 text-slate-400" />
        <span className="truncate">Search platform...</span>
        <kbd className="ml-auto hidden sm:inline-flex items-center gap-0.5 rounded border border-slate-300 bg-white px-1.5 text-[10px] font-mono text-slate-400 dark:border-slate-700 dark:bg-slate-950">
          <Command className="h-2.5 w-2.5" /> K
        </kbd>
      </button>

      {/* Search Modal Overlay */}
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center bg-slate-950/50 p-4 pt-20 backdrop-blur-sm">
          <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-4 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
              <div className="flex items-center gap-2 w-full">
                <Search className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
                <Input
                  autoFocus
                  placeholder="Type to search events, applications, volunteers..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  className="border-none focus-visible:ring-0 text-sm h-8"
                />
              </div>
              <button
                onClick={() => setIsOpen(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="py-8 text-center text-xs text-slate-500 dark:text-slate-400">
              {query ? (
                <p>No results found for &quot;<span className="font-semibold text-slate-900 dark:text-white">{query}</span>&quot;</p>
              ) : (
                <p>Start typing to search across events, certificates, and users...</p>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}

"use client";

import { useTheme } from "next-themes";
import { Sun, Moon, Laptop, KeyRound } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PageHeader } from "@/components/common/page-header";

export default function OrganizerSettingsPage() {
  const { theme, setTheme } = useTheme();

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Organizer Settings"
        description="Configure dashboard theme, notification alerts, and security credentials."
      />

      <Card>
        <CardHeader>
          <CardTitle className="text-base font-bold">Theme Preferences</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-4">
            <button
              onClick={() => setTheme("light")}
              className={`flex flex-col items-center justify-center p-4 rounded-xl border transition-all ${
                theme === "light"
                  ? "border-indigo-600 bg-indigo-50/50 text-indigo-600 dark:bg-indigo-950/40"
                  : "border-slate-200 dark:border-slate-800 text-slate-600"
              }`}
            >
              <Sun className="h-6 w-6 mb-2" />
              <span className="text-xs font-bold">Light</span>
            </button>

            <button
              onClick={() => setTheme("dark")}
              className={`flex flex-col items-center justify-center p-4 rounded-xl border transition-all ${
                theme === "dark"
                  ? "border-indigo-600 bg-indigo-50/50 text-indigo-600 dark:bg-indigo-950/40"
                  : "border-slate-200 dark:border-slate-800 text-slate-600"
              }`}
            >
              <Moon className="h-6 w-6 mb-2" />
              <span className="text-xs font-bold">Dark</span>
            </button>

            <button
              onClick={() => setTheme("system")}
              className={`flex flex-col items-center justify-center p-4 rounded-xl border transition-all ${
                theme === "system"
                  ? "border-indigo-600 bg-indigo-50/50 text-indigo-600 dark:bg-indigo-950/40"
                  : "border-slate-200 dark:border-slate-800 text-slate-600"
              }`}
            >
              <Laptop className="h-6 w-6 mb-2" />
              <span className="text-xs font-bold">System</span>
            </button>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base font-bold">Account Security</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Current Password
            </label>
            <Input type="password" placeholder="••••••••" />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              New Password
            </label>
            <Input type="password" placeholder="••••••••" />
          </div>

          <Button onClick={() => toast.success("Password updated successfully!")} className="font-semibold text-xs">
            <KeyRound className="mr-2 h-4 w-4" /> Update Password
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}

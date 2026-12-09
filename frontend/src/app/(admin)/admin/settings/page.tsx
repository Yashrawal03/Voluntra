"use client";

import { useTheme } from "next-themes";
import { Sun, Moon, Laptop, KeyRound } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PageHeader } from "@/components/common/page-header";

export default function AdminSettingsPage() {
  const { theme, setTheme } = useTheme();

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <PageHeader
        title="Admin Security & Preferences"
        description="Configure theme, security policies, and credential keys."
      />

      <Card className="border-slate-800 bg-slate-900 text-white">
        <CardHeader>
          <CardTitle className="text-base font-bold">Console Theme</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-4">
            <button
              onClick={() => setTheme("light")}
              className={`flex flex-col items-center justify-center p-4 rounded-xl border transition-all ${
                theme === "light"
                  ? "border-red-600 bg-red-950/40 text-red-400"
                  : "border-slate-800 text-slate-400"
              }`}
            >
              <Sun className="h-6 w-6 mb-2" />
              <span className="text-xs font-bold">Light</span>
            </button>

            <button
              onClick={() => setTheme("dark")}
              className={`flex flex-col items-center justify-center p-4 rounded-xl border transition-all ${
                theme === "dark"
                  ? "border-red-600 bg-red-950/40 text-red-400"
                  : "border-slate-800 text-slate-400"
              }`}
            >
              <Moon className="h-6 w-6 mb-2" />
              <span className="text-xs font-bold">Dark</span>
            </button>

            <button
              onClick={() => setTheme("system")}
              className={`flex flex-col items-center justify-center p-4 rounded-xl border transition-all ${
                theme === "system"
                  ? "border-red-600 bg-red-950/40 text-red-400"
                  : "border-slate-800 text-slate-400"
              }`}
            >
              <Laptop className="h-6 w-6 mb-2" />
              <span className="text-xs font-bold">System</span>
            </button>
          </div>
        </CardContent>
      </Card>

      <Card className="border-slate-800 bg-slate-900 text-white">
        <CardHeader>
          <CardTitle className="text-base font-bold">Password Security</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1">
              Current Admin Password
            </label>
            <Input type="password" placeholder="••••••••" className="bg-slate-950 border-slate-800" />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1">
              New Security Password
            </label>
            <Input type="password" placeholder="••••••••" className="bg-slate-950 border-slate-800" />
          </div>

          <Button onClick={() => toast.success("Admin password updated!")} className="font-bold text-xs bg-red-600 hover:bg-red-500 text-white">
            <KeyRound className="mr-2 h-4 w-4" /> Update Master Password
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}

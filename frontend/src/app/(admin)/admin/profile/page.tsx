"use client";

import { ShieldCheck } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import { PageHeader } from "@/components/common/page-header";
import { useAuthStore } from "@/stores/use-auth-store";

export default function AdminProfilePage() {
  const user = useAuthStore((state) => state.user);

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <PageHeader
        title="Admin Profile"
        description="Master Administrator System Identity Credentials."
      />

      <Card className="border-red-900/40 bg-slate-900 text-white">
        <CardContent className="p-8 text-center space-y-4">
          <div className="mx-auto flex h-24 w-24 items-center justify-center rounded-3xl bg-red-600 text-white text-3xl font-extrabold shadow-xl">
            {user?.full_name ? user.full_name.charAt(0).toUpperCase() : "A"}
          </div>

          <div>
            <h3 className="text-xl font-bold text-white">{user?.full_name}</h3>
            <p className="text-xs text-slate-400">{user?.email}</p>
          </div>

          <div className="pt-2 flex justify-center">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/20 border border-red-500/40 px-3.5 py-1 text-xs font-bold text-red-300">
              <ShieldCheck className="h-4 w-4" /> MASTER ADMINISTRATOR
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

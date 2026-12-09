"use client";

import { useQuery } from "@tanstack/react-query";
import { QrCode, ShieldCheck, Download, Sparkles, HeartHandshake } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";
import { PageHeader } from "@/components/common/page-header";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { useAuthStore } from "@/stores/use-auth-store";
import { formatDate } from "@/lib/formatters";

export default function DigitalIDCardPage() {
  const user = useAuthStore((state) => state.user);

  const { data: idCard, isLoading } = useQuery({
    queryKey: ["volunteer-id-card"],
    queryFn: () => volunteerService.getVolunteerIDCard(),
  });

  const handleDownload = () => {
    toast.success("Downloading Digital Volunteer ID Card...");
  };

  return (
    <div className="space-y-8">
      <PageHeader
        title="Digital Volunteer ID Card"
        description="Your official verified digital identity credential for event check-in."
      />

      <div className="flex flex-col items-center justify-center py-6">
        {isLoading ? (
          <div className="py-16 text-center"><Spinner size="lg" /></div>
        ) : (
          <div className="w-full max-w-md space-y-6">
            {/* The Digital ID Card */}
            <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-indigo-950 to-purple-950 p-6 text-white shadow-2xl border border-indigo-500/30">
              {/* Background Glow Overlay */}
              <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-indigo-500/20 blur-3xl" />
              <div className="pointer-events-none absolute -left-20 -bottom-20 h-64 w-64 rounded-full bg-purple-500/20 blur-3xl" />

              {/* Card Header */}
              <div className="flex items-center justify-between border-b border-white/10 pb-4 relative z-10">
                <div className="flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-white">
                    <HeartHandshake className="h-5 w-5" />
                  </div>
                  <div>
                    <span className="text-sm font-bold tracking-tight">Voluntra</span>
                    <span className="block text-[9px] font-bold text-indigo-400 uppercase tracking-widest -mt-1">
                      Official ID Card
                    </span>
                  </div>
                </div>
                <div className="inline-flex items-center gap-1 rounded-full bg-emerald-500/20 border border-emerald-500/40 px-2.5 py-0.5 text-[10px] font-bold text-emerald-300">
                  <ShieldCheck className="h-3 w-3" /> VERIFIED
                </div>
              </div>

              {/* Card Body */}
              <div className="my-6 flex items-center gap-5 relative z-10">
                {/* Avatar */}
                <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-tr from-indigo-500 to-purple-500 text-white font-extrabold text-2xl shadow-lg border-2 border-white/20">
                  {user?.full_name ? user.full_name.charAt(0).toUpperCase() : "V"}
                </div>

                {/* Details */}
                <div className="space-y-1">
                  <h3 className="text-lg font-extrabold text-white leading-tight">
                    {user?.full_name || idCard?.volunteer_name || "Volunteer"}
                  </h3>
                  <p className="text-xs text-indigo-200">ID: #{idCard?.volunteer_card_id || user?.id.substring(0, 8).toUpperCase()}</p>
                  <p className="text-[11px] text-slate-400">
                    Member Since: {formatDate(idCard?.member_since || user?.created_at || new Date().toISOString())}
                  </p>
                  <div className="pt-1">
                    <span className="rounded-md bg-amber-400/20 border border-amber-400/40 px-2 py-0.5 text-[10px] font-bold text-amber-300 uppercase tracking-wider">
                      <Sparkles className="inline h-3 w-3 mr-0.5" /> GOLD TIER VOLUNTEER
                    </span>
                  </div>
                </div>
              </div>

              {/* QR Code Container Footer */}
              <div className="flex items-center justify-between rounded-2xl bg-white/10 p-4 backdrop-blur-md border border-white/10 relative z-10">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-wider text-indigo-300">QR Check-In Token</p>
                  <p className="text-xs text-slate-300 mt-0.5">Scan at event venue entrance</p>
                </div>
                <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-white p-1 text-slate-900 shadow-md">
                  <QrCode className="h-full w-full" />
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center gap-3">
              <Button onClick={handleDownload} className="flex-1 font-semibold">
                <Download className="mr-2 h-4 w-4" /> Download Card
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

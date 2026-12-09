"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, FileCheck2 } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function AdminApplicationsPage() {
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["admin-applications-list", search],
    queryFn: () => adminService.getApplications({ search: search || undefined }),
  });

  const applications = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Global Applications Log"
        description="Monitor candidate submissions across all volunteer drives in real-time."
      />

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
        <Input
          placeholder="Search applications..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9 bg-slate-900 border-slate-800 text-white placeholder:text-slate-600"
        />
      </div>

      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : applications.length === 0 ? (
        <EmptyState title="No Applications Logged" description="No platform applications match current query." />
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900 shadow-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 font-bold uppercase">
                <th className="p-4">Applicant</th>
                <th className="p-4">Event Drive</th>
                <th className="p-4">Status</th>
                <th className="p-4">Submitted Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {applications.map((app) => (
                <tr key={app.id} className="hover:bg-slate-800/40">
                  <td className="p-4 font-bold text-white flex items-center gap-2">
                    <FileCheck2 className="h-4 w-4 text-indigo-400" /> {app.volunteer?.full_name || "Applicant Volunteer"}
                  </td>
                  <td className="p-4 text-slate-300">{app.event?.title || "Community Drive"}</td>
                  <td className="p-4"><Badge variant="default" className="capitalize text-[10px]">{app.status}</Badge></td>
                  <td className="p-4 text-slate-400">{formatDate(app.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

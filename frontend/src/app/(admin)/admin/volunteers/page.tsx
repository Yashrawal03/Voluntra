"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, UserCheck } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function AdminVolunteersPage() {
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["admin-volunteers-list", search],
    queryFn: () => adminService.getVolunteers({ search: search || undefined }),
  });

  const volunteers = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Volunteers Directory"
        description="View all active volunteer profiles, trust scores, and digital ID card credentials."
      />

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
        <Input
          placeholder="Search volunteers by name or email..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9 bg-slate-900 border-slate-800 text-white placeholder:text-slate-600"
        />
      </div>

      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : volunteers.length === 0 ? (
        <EmptyState title="No Volunteers Found" description="No volunteer accounts matching search." />
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900 shadow-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 font-bold uppercase">
                <th className="p-4">Volunteer Name</th>
                <th className="p-4">Email</th>
                <th className="p-4">Digital ID</th>
                <th className="p-4">Trust Score</th>
                <th className="p-4">Joined Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {volunteers.map((v) => (
                <tr key={v.id} className="hover:bg-slate-800/40">
                  <td className="p-4 font-bold text-white flex items-center gap-2">
                    <UserCheck className="h-4 w-4 text-emerald-400" /> {v.full_name}
                  </td>
                  <td className="p-4 text-slate-400">{v.email}</td>
                  <td className="p-4 font-mono text-indigo-400">
                    #{v.volunteer_card_id || v.id.substring(0, 8).toUpperCase()}
                  </td>
                  <td className="p-4 font-bold text-emerald-400">{v.trust_score ?? 100} / 100</td>
                  <td className="p-4 text-slate-400">{formatDate(v.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

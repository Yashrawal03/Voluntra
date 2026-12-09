"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, Building2, ShieldCheck } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function AdminOrganizersPage() {
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["admin-organizers-list", search],
    queryFn: () => adminService.getOrganizers({ search: search || undefined }),
  });

  const organizers = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Organizers Directory"
        description="View all registered NGOs, foundations, and verified institutions hosting volunteer drives."
      />

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
        <Input
          placeholder="Search organizers by name or email..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9 bg-slate-900 border-slate-800 text-white placeholder:text-slate-600"
        />
      </div>

      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : organizers.length === 0 ? (
        <EmptyState title="No Organizers Found" description="No organizer accounts matching search." />
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900 shadow-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 font-bold uppercase">
                <th className="p-4">Organization Name</th>
                <th className="p-4">Email</th>
                <th className="p-4">Verification</th>
                <th className="p-4">Joined Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {organizers.map((o) => (
                <tr key={o.id} className="hover:bg-slate-800/40">
                  <td className="p-4 font-bold text-white flex items-center gap-2">
                    <Building2 className="h-4 w-4 text-indigo-400" /> {o.full_name}
                  </td>
                  <td className="p-4 text-slate-400">{o.email}</td>
                  <td className="p-4">
                    <span className="text-emerald-400 font-bold flex items-center gap-1">
                      <ShieldCheck className="h-3.5 w-3.5" /> VERIFIED
                    </span>
                  </td>
                  <td className="p-4 text-slate-400">{formatDate(o.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

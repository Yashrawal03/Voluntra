"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function AdminAuditLogsPage() {
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["admin-audit-logs-list", search],
    queryFn: () => adminService.getAuditLogs({ search: search || undefined }),
  });

  const logs = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="System Security Audit Trail"
        description="Immutably track all administrative actions, organizer registrations, and security events."
      />

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
        <Input
          placeholder="Filter audit logs..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9 bg-slate-900 border-slate-800 text-white placeholder:text-slate-600"
        />
      </div>

      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : logs.length === 0 ? (
        <EmptyState title="No Audit Logs" description="No system actions recorded matching query." />
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900 shadow-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 font-bold uppercase">
                <th className="p-4">Action</th>
                <th className="p-4">User</th>
                <th className="p-4">Module</th>
                <th className="p-4">IP Address</th>
                <th className="p-4">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300 font-mono">
              {logs.map((log) => (
                <tr key={log.id} className="hover:bg-slate-800/40">
                  <td className="p-4 font-bold text-red-400">{log.action}</td>
                  <td className="p-4 text-white">{log.user_email}</td>
                  <td className="p-4 text-slate-400">{log.module}</td>
                  <td className="p-4 text-slate-500">{log.ip_address || "127.0.0.1"}</td>
                  <td className="p-4 text-slate-400">{formatDate(log.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

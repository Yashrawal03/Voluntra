"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, Calendar } from "lucide-react";

import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function AdminEventsPage() {
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["admin-events-list", search, status],
    queryFn: () =>
      adminService.getEvents({
        search: search || undefined,
        status: status || undefined,
      }),
  });

  const events = data?.data || data?.items || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Events Moderation Suite"
        description="Monitor and moderate all volunteer drives published across the Voluntra network."
      />

      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900 p-4">
        <div className="relative flex-1 w-full">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <Input
            placeholder="Search events by title or location..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9 bg-slate-950 border-slate-800 text-white placeholder:text-slate-600"
          />
        </div>

        <Select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="w-full sm:w-44 bg-slate-950 border-slate-800 text-white"
        >
          <option value="">All Statuses</option>
          <option value="draft">Draft</option>
          <option value="published">Published</option>
          <option value="completed">Completed</option>
        </Select>
      </div>

      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : events.length === 0 ? (
        <EmptyState title="No Events Found" description="No events match current parameters." />
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900 shadow-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 font-bold uppercase">
                <th className="p-4">Event Title</th>
                <th className="p-4">Category</th>
                <th className="p-4">Location</th>
                <th className="p-4">Start Time</th>
                <th className="p-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {events.map((e) => (
                <tr key={e.id} className="hover:bg-slate-800/40">
                  <td className="p-4 font-bold text-white flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-indigo-400" /> {e.title}
                  </td>
                  <td className="p-4"><Badge variant="default" className="capitalize text-[10px]">{e.category}</Badge></td>
                  <td className="p-4 text-slate-400">{e.location_name}</td>
                  <td className="p-4 text-slate-400">{formatDate(e.start_time)}</td>
                  <td className="p-4 font-bold capitalize text-emerald-400">{e.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

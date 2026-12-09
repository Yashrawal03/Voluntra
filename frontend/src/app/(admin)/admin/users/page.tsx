"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { Search, Ban, Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { adminService } from "@/features/admin/services/admin.service";
import { formatDate } from "@/lib/formatters";

export default function UsersManagementPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ["admin-users-list", page, search, roleFilter],
    queryFn: () =>
      adminService.getUsers({
        page,
        page_size: 10,
        search: search || undefined,
        role: roleFilter || undefined,
      }),
  });

  const suspendMutation = useMutation({
    mutationFn: (userId: string) => adminService.toggleSuspendUser(userId),
    onSuccess: () => {
      toast.success("User status toggled successfully.");
      queryClient.invalidateQueries({ queryKey: ["admin-users-list"] });
    },
    onError: (err: unknown) => {
      const axiosError = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(axiosError.response?.data?.error?.message || "Failed to update user status.");
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (userId: string) => adminService.deleteUser(userId),
    onSuccess: () => {
      toast.success("User account deleted.");
      queryClient.invalidateQueries({ queryKey: ["admin-users-list"] });
    },
    onError: (err: unknown) => {
      const axiosError = err as { response?: { data?: { error?: { message?: string } } } };
      toast.error(axiosError.response?.data?.error?.message || "Failed to delete user.");
    },
  });

  const users = data?.data || data?.items || [];
  const totalPages = data?.meta?.total_pages || data?.total_pages || 1;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Platform User Management"
        description="View all registered Volunteers, Organizers, and Admins across Voluntra."
      />

      {/* Filters Bar */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 rounded-2xl border border-slate-800 bg-slate-900 p-4 shadow-sm">
        <div className="relative flex-1 w-full">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <Input
            placeholder="Search by full name, email, or phone..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9 bg-slate-950 border-slate-800 text-white placeholder:text-slate-600"
          />
        </div>

        <Select
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value)}
          className="w-full sm:w-44 bg-slate-950 border-slate-800 text-white"
        >
          <option value="">All Roles</option>
          <option value="volunteer">Volunteers</option>
          <option value="organizer">Organizers</option>
          <option value="admin">Admins</option>
        </Select>
      </div>

      {/* Users Table */}
      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : users.length === 0 ? (
        <EmptyState
          title="No Users Found"
          description="No registered accounts match your current filter parameters."
        />
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-slate-800 bg-slate-900 shadow-xl">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-950/60 text-slate-400 font-bold uppercase tracking-wider">
                <th className="p-4">User</th>
                <th className="p-4">Role</th>
                <th className="p-4">Trust Score</th>
                <th className="p-4">Status</th>
                <th className="p-4">Joined Date</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="p-4">
                    <div className="flex items-center gap-3">
                      <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-slate-800 text-white font-bold text-xs">
                        {u.full_name ? u.full_name.charAt(0).toUpperCase() : "U"}
                      </div>
                      <div>
                        <p className="font-bold text-white">{u.full_name}</p>
                        <p className="text-[11px] text-slate-500">{u.email}</p>
                      </div>
                    </div>
                  </td>
                  <td className="p-4">
                    <Badge variant="default" className="capitalize text-[10px]">
                      {u.role}
                    </Badge>
                  </td>
                  <td className="p-4 font-bold text-indigo-400">
                    {u.trust_score ?? 100} / 100
                  </td>
                  <td className="p-4">
                    {u.is_suspended ? (
                      <span className="text-red-400 font-bold">Suspended</span>
                    ) : (
                      <span className="text-emerald-400 font-bold">Active</span>
                    )}
                  </td>
                  <td className="p-4 text-slate-400">{formatDate(u.created_at)}</td>
                  <td className="p-4 text-right space-x-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => suspendMutation.mutate(u.id)}
                      disabled={suspendMutation.isPending}
                      className="text-amber-400 border-amber-900/50 hover:bg-amber-950/40 text-[11px]"
                    >
                      <Ban className="mr-1 h-3 w-3" /> {u.is_suspended ? "Activate" : "Suspend"}
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        if (confirm(`Delete account for ${u.full_name}?`)) {
                          deleteMutation.mutate(u.id);
                        }
                      }}
                      className="text-red-400 border-red-900/50 hover:bg-red-950/40 text-[11px]"
                    >
                      <Trash2 className="h-3 w-3" />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-4">
          <Button
            variant="outline"
            size="sm"
            disabled={page === 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            Previous
          </Button>
          <span className="text-xs font-semibold text-slate-400">
            Page {page} of {totalPages}
          </span>
          <Button
            variant="outline"
            size="sm"
            disabled={page === totalPages}
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
          >
            Next
          </Button>
        </div>
      )}
    </div>
  );
}

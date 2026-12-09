"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import {
  Search,
  Calendar,
  MapPin,
  LayoutGrid,
  List,
  ArrowRight,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Spinner } from "@/components/ui/spinner";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { ROUTES } from "@/config/routes";
import { volunteerService } from "@/features/volunteer/services/volunteer.service";
import { formatDate } from "@/lib/formatters";

export default function BrowseEventsPage() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [viewMode, setViewMode] = useState<"grid" | "list">("grid");
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ["volunteer-browse-events", page, search, category],
    queryFn: () =>
      volunteerService.getEvents({
        page,
        page_size: 9,
        search: search || undefined,
        category: category || undefined,
      }),
  });

  const events = data?.data || data?.items || [];
  const totalPages = data?.meta?.total_pages || data?.total_pages || 1;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Browse Volunteer Drives"
        description="Discover community events and apply for volunteer roles near you."
      />

      {/* Filter Bar */}
      <div className="flex flex-col md:flex-row items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 shadow-sm">
        <div className="relative flex-1 w-full">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <Input
            placeholder="Search by event title, location, or skill..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9"
          />
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto">
          <Select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full md:w-44"
          >
            <option value="">All Categories</option>
            <option value="environment">Environment</option>
            <option value="education">Education</option>
            <option value="healthcare">Healthcare</option>
            <option value="community">Community</option>
            <option value="disaster">Disaster Relief</option>
          </Select>

          <div className="flex items-center rounded-xl border border-slate-200 p-1 dark:border-slate-800">
            <button
              onClick={() => setViewMode("grid")}
              className={`rounded-lg p-1.5 transition-colors ${
                viewMode === "grid" ? "bg-indigo-600 text-white" : "text-slate-500"
              }`}
            >
              <LayoutGrid className="h-4 w-4" />
            </button>
            <button
              onClick={() => setViewMode("list")}
              className={`rounded-lg p-1.5 transition-colors ${
                viewMode === "list" ? "bg-indigo-600 text-white" : "text-slate-500"
              }`}
            >
              <List className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Events Grid / List */}
      {isLoading ? (
        <div className="py-16 text-center"><Spinner size="lg" /></div>
      ) : events.length === 0 ? (
        <EmptyState
          title="No Events Found"
          description="Try adjusting your search query or filters to find upcoming volunteer drives."
          actionLabel="Reset Search"
          onAction={() => {
            setSearch("");
            setCategory("");
          }}
        />
      ) : (
        <div className={viewMode === "grid" ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" : "space-y-4"}>
          {events.map((event) => (
            <Card
              key={event.id}
              className="group overflow-hidden hover:shadow-xl hover:border-indigo-300 dark:hover:border-indigo-800 transition-all duration-300"
            >
              <CardContent className="p-5 flex flex-col justify-between h-full space-y-4">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <Badge variant="default" className="capitalize text-[10px]">
                      {event.category}
                    </Badge>
                    <span className="text-xs text-slate-400 font-medium">
                      {event.status === "published" ? "Open for Registration" : event.status}
                    </span>
                  </div>

                  <h3 className="mt-3 text-lg font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 transition-colors line-clamp-1">
                    {event.title}
                  </h3>

                  <p className="mt-2 text-xs text-slate-600 dark:text-slate-400 line-clamp-2 leading-relaxed">
                    {event.description}
                  </p>
                </div>

                <div className="space-y-2 pt-3 border-t border-slate-100 dark:border-slate-800 text-xs text-slate-500">
                  <div className="flex items-center gap-2">
                    <Calendar className="h-4 w-4 text-indigo-500 shrink-0" />
                    <span>{formatDate(event.start_time)}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <MapPin className="h-4 w-4 text-emerald-500 shrink-0" />
                    <span className="truncate">{event.location_name || "Location TBD"}</span>
                  </div>
                </div>

                <Link href={ROUTES.VOLUNTEER.EVENT_DETAILS(event.id)} className="block pt-2">
                  <Button className="w-full text-xs font-semibold">
                    View Details & Apply <ArrowRight className="ml-1.5 h-3.5 w-3.5" />
                  </Button>
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-6">
          <Button
            variant="outline"
            size="sm"
            disabled={page === 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            Previous
          </Button>
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">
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

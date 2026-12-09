"use client";

import { BarChart3, TrendingUp, Award, Users, Download } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { StatCard } from "@/components/common/stat-card";
import { PageHeader } from "@/components/common/page-header";

export default function AdminReportsPage() {
  const handleExportCSV = () => {
    toast.success("Exporting platform analytics report (CSV)...");
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Platform Analytics & Executive Reports"
        description="Comprehensive data visualization for registrations, turnout metrics, and certificate ledgers."
        action={
          <Button onClick={handleExportCSV} className="bg-red-600 hover:bg-red-500 text-white font-bold text-xs">
            <Download className="mr-1.5 h-3.5 w-3.5" /> Export Data (CSV)
          </Button>
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard title="Active Volunteers" value="12,500+" icon={<Users className="h-5 w-5" />} description="Verified nationwide" />
        <StatCard title="Total Drives" value="1,200+" icon={<BarChart3 className="h-5 w-5" />} description="Across 45 cities" />
        <StatCard title="Total Hours" value="45,000+" icon={<TrendingUp className="h-5 w-5" />} description="Community service" />
        <StatCard title="PDF Ledgers" value="8,500+" icon={<Award className="h-5 w-5" />} description="100% Cryptographic" />
      </div>
    </div>
  );
}

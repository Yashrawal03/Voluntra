"use client";

import { TrendingUp, Users, Award, Calendar } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatCard } from "@/components/common/stat-card";
import { PageHeader } from "@/components/common/page-header";

export default function OrganizerAnalyticsPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Organizer Impact & Analytics"
        description="Track total turnout rates, volunteer hours served, and event performance metric trends."
      />

      {/* Overview Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          title="Total Events Hosted"
          value="18"
          icon={<Calendar className="h-5 w-5" />}
          description="+3 this month"
        />
        <StatCard
          title="Applications Received"
          value="246"
          icon={<Users className="h-5 w-5" />}
          description="88% approval rate"
        />
        <StatCard
          title="Volunteer Hours"
          value="1,240 hrs"
          icon={<TrendingUp className="h-5 w-5" />}
          description="Total community service"
        />
        <StatCard
          title="Certificates Awarded"
          value="182"
          icon={<Award className="h-5 w-5" />}
          description="100% PDF verified"
        />
      </div>

      {/* Visual Analytics Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-bold">Monthly Turnout Ratio</CardTitle>
          </CardHeader>
          <CardContent className="h-64 flex flex-col justify-end space-y-4">
            <div className="flex items-end justify-between h-44 gap-4 px-4 border-b border-slate-200 dark:border-slate-800 pb-2">
              {[
                { month: "Jan", val: "60%" },
                { month: "Feb", val: "75%" },
                { month: "Mar", val: "85%" },
                { month: "Apr", val: "92%" },
                { month: "May", val: "88%" },
                { month: "Jun", val: "95%" },
              ].map((bar, i) => (
                <div key={i} className="flex flex-col items-center gap-2 flex-1">
                  <div
                    style={{ height: bar.val }}
                    className="w-full bg-gradient-to-t from-indigo-600 to-purple-500 rounded-t-lg transition-all"
                  />
                  <span className="text-[10px] font-bold text-slate-500">{bar.month}</span>
                </div>
              ))}
            </div>
            <p className="text-xs text-slate-500 text-center">Average Turnout Rate: 88.5%</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base font-bold">Category Distribution</CardTitle>
          </CardHeader>
          <CardContent className="h-64 flex flex-col justify-center space-y-4">
            <div className="space-y-3">
              {[
                { cat: "Environment & Clean Energy", pct: "45%", color: "bg-emerald-500" },
                { cat: "Education & Mentorship", pct: "25%", color: "bg-indigo-500" },
                { cat: "Healthcare & Blood Donation", pct: "18%", color: "bg-purple-500" },
                { cat: "Community & Food Relief", pct: "12%", color: "bg-amber-500" },
              ].map((c, idx) => (
                <div key={idx} className="space-y-1">
                  <div className="flex items-center justify-between text-xs font-semibold">
                    <span className="text-slate-700 dark:text-slate-300">{c.cat}</span>
                    <span className="text-slate-900 dark:text-white font-bold">{c.pct}</span>
                  </div>
                  <div className="h-2 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                    <div style={{ width: c.pct }} className={`h-full ${c.color} rounded-full`} />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

"use client";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { BarChartCard, DonutChart, TrendChart } from "@/components/dashboard/charts";
import { PageIntro, StatCard } from "@/components/dashboard/dashboard-shell";
import { api } from "@/lib/api";
import type { DashboardOverview } from "@/lib/types";
import { currency } from "@/lib/utils";

export default function AdminOverview() {
  const { data, isLoading } = useQuery({
    queryKey: ["analytics-overview"],
    queryFn: async () => (await api.get<DashboardOverview>("/analytics/overview")).data,
  });

  if (isLoading || !data) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[0, 1, 2, 3].map((i) => (
          <div key={i} className="skeleton h-28" />
        ))}
      </div>
    );
  }

  return (
    <div>
      <PageIntro title="Business overview" description="Live metrics across your organization." />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {data.cards.map((c) => (
          <StatCard
            key={c.label}
            label={c.label}
            value={c.unit === "$" ? currency(c.value) : c.value.toLocaleString()}
            hint={c.delta_pct != null ? `${c.delta_pct >= 0 ? "▲" : "▼"} ${Math.abs(c.delta_pct)}% vs last month` : undefined}
            accent={c.label.includes("Pending") ? "amber" : "brand"}
          />
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Appointments trend</h3>
          <div className="mt-4">
            <TrendChart data={data.appointments_trend} color="#0b3a67" />
          </div>
        </div>
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Revenue trend</h3>
          <div className="mt-4">
            <TrendChart data={data.revenue_trend} color="#1a936f" />
          </div>
        </div>
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Assessments by type</h3>
          <div className="mt-4">
            {data.assessments_by_type.length ? (
              <DonutChart data={data.assessments_by_type} />
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No assessment data yet.</p>
            )}
          </div>
        </div>
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Service popularity</h3>
          <div className="mt-4">
            {data.service_popularity.length ? (
              <BarChartCard data={data.service_popularity} />
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No booking data yet.</p>
            )}
          </div>
        </div>
      </div>

      <div className="mt-6 flex flex-wrap gap-3">
        <Link href="/admin/assessments" className="btn-accent">
          Open review center
        </Link>
        <Link href="/admin/ai" className="btn-outline">
          AI workspace
        </Link>
        <Link href="/admin/analytics" className="btn-outline">
          Detailed analytics
        </Link>
      </div>
    </div>
  );
}

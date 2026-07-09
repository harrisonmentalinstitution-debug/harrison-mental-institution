"use client";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { toast } from "sonner";

import { BarChartCard, DonutChart, TrendChart } from "@/components/dashboard/charts";
import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, API_V1, apiError, tokenStore } from "@/lib/api";
import type { DashboardOverview } from "@/lib/types";

async function downloadReportPdf(reportType: string) {
  const res = await fetch(`${API_V1}/analytics/report.pdf`, {
    method: "POST",
    headers: { Authorization: `Bearer ${tokenStore.access}`, "Content-Type": "application/json" },
    body: JSON.stringify({ report_type: reportType }),
  });
  if (!res.ok) return toast.error("Could not generate report.");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${reportType}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}

export default function AdminAnalytics() {
  const { data } = useQuery({
    queryKey: ["analytics-overview"],
    queryFn: async () => (await api.get<DashboardOverview>("/analytics/overview")).data,
  });

  const download = useMutation({
    mutationFn: (type: string) => downloadReportPdf(type),
    onError: (e) => toast.error(apiError(e)),
  });

  return (
    <div>
      <PageIntro title="Analytics" description="Interactive insights across your platform." />

      <div className="mb-4 flex flex-wrap gap-2">
        {["monthly_summary", "assessment_analytics", "revenue", "staff_productivity"].map((t) => (
          <button key={t} onClick={() => download.mutate(t)} className="btn-outline text-xs">
            <Download className="h-3.5 w-3.5" /> {t.replace(/_/g, " ")} PDF
          </button>
        ))}
      </div>

      {data && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="card">
            <h3 className="font-semibold text-brand-900 dark:text-white">Appointments</h3>
            <TrendChart data={data.appointments_trend} color="#0b3a67" />
          </div>
          <div className="card">
            <h3 className="font-semibold text-brand-900 dark:text-white">Revenue</h3>
            <TrendChart data={data.revenue_trend} color="#1a936f" />
          </div>
          <div className="card">
            <h3 className="font-semibold text-brand-900 dark:text-white">Assessments by type</h3>
            {data.assessments_by_type.length ? (
              <DonutChart data={data.assessments_by_type} />
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No data yet.</p>
            )}
          </div>
          <div className="card">
            <h3 className="font-semibold text-brand-900 dark:text-white">Therapist utilization</h3>
            {data.therapist_utilization.length ? (
              <BarChartCard data={data.therapist_utilization} />
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No completed sessions yet.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

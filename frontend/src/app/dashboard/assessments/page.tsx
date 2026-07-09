"use client";
import { useQuery } from "@tanstack/react-query";
import { Download, FileText } from "lucide-react";
import Link from "next/link";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { DisclaimerBanner } from "@/components/marketing/section-heading";
import { api, API_V1, tokenStore } from "@/lib/api";
import type { PatientSubmission } from "@/lib/types";
import { ASSESSMENT_DISCLAIMER, formatDateTime } from "@/lib/utils";

const STATUS_STYLES: Record<string, string> = {
  approved: "bg-soft-100 text-soft-700",
  rejected: "bg-rose-100 text-rose-700",
  submitted: "bg-amber-100 text-amber-700",
  under_review: "bg-amber-100 text-amber-700",
  info_requested: "bg-amber-100 text-amber-700",
  in_progress: "bg-cloud-200 text-slate-600",
};

async function downloadReport(id: number) {
  const res = await fetch(`${API_V1}/assessments/submissions/${id}/report.pdf`, {
    headers: { Authorization: `Bearer ${tokenStore.access}` },
  });
  if (!res.ok) return;
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `assessment-report-${id}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}

export default function PatientAssessments() {
  const { data: submissions = [], isLoading } = useQuery({
    queryKey: ["my-submissions"],
    queryFn: async () => (await api.get<PatientSubmission[]>("/assessments/submissions/mine")).data,
  });

  return (
    <div>
      <PageIntro title="My assessments" description="Your screenings and released reports." />
      <div className="mb-6">
        <DisclaimerBanner text={ASSESSMENT_DISCLAIMER} />
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[0, 1, 2].map((i) => (
            <div key={i} className="skeleton h-24" />
          ))}
        </div>
      ) : submissions.length === 0 ? (
        <div className="card text-center">
          <p className="text-slate-500">You haven&apos;t completed any screenings yet.</p>
          <Link href="/assessments" className="btn-accent mt-4">
            Browse assessments
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {submissions.map((s) => (
            <div key={s.id} className="card">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="font-semibold text-brand-900 dark:text-white">Screening #{s.id}</p>
                  <p className="text-xs text-slate-500">
                    {s.submitted_at ? `Submitted ${formatDateTime(s.submitted_at)}` : "In progress"}
                  </p>
                </div>
                <span className={`badge capitalize ${STATUS_STYLES[s.status] ?? ""}`}>
                  {s.status.replace(/_/g, " ")}
                </span>
              </div>

              {s.status === "approved" && s.released_report && (
                <div className="mt-4 rounded-xl bg-cloud-50 p-4 dark:bg-slate-800/50">
                  <p className="flex items-center gap-2 text-sm font-semibold text-brand-900 dark:text-white">
                    <FileText className="h-4 w-4 text-soft-500" /> Reviewer report
                  </p>
                  <p className="mt-2 whitespace-pre-line text-sm text-slate-600 dark:text-slate-300">
                    {s.released_report}
                  </p>
                  {s.recommend_appointment && (
                    <Link href="/book" className="btn-accent mt-4">
                      Book a recommended appointment
                    </Link>
                  )}
                  <button onClick={() => downloadReport(s.id)} className="btn-outline mt-4 sm:ml-3">
                    <Download className="h-4 w-4" /> Download PDF
                  </button>
                </div>
              )}

              {["submitted", "under_review", "info_requested"].includes(s.status) && (
                <p className="mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-800 dark:bg-amber-500/10 dark:text-amber-200">
                  Your responses are being reviewed by a licensed professional. You&apos;ll be
                  notified when your report is ready.
                </p>
              )}

              {s.status === "in_progress" && (
                <Link href={`/assessment/${s.id}`} className="btn-accent mt-4">
                  Resume assessment ({s.progress}%)
                </Link>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

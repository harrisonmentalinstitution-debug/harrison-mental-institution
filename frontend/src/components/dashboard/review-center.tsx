"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, Download, Flag } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { api, API_V1, apiError, tokenStore } from "@/lib/api";
import type { Paginated, ReviewerSubmission } from "@/lib/types";
import { cn, formatDateTime } from "@/lib/utils";

const SEVERITY_COLORS: Record<string, string> = {
  minimal: "bg-soft-100 text-soft-700",
  mild: "bg-emerald-100 text-emerald-700",
  moderate: "bg-amber-100 text-amber-700",
  moderately_severe: "bg-orange-100 text-orange-700",
  severe: "bg-rose-100 text-rose-700",
};

async function downloadReport(id: number) {
  const res = await fetch(`${API_V1}/assessments/submissions/${id}/report.pdf`, {
    headers: { Authorization: `Bearer ${tokenStore.access}` },
  });
  if (!res.ok) return toast.error("Unable to download report.");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `assessment-${id}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}

export function ReviewCenter() {
  const qc = useQueryClient();
  const [priorityOnly, setPriorityOnly] = useState(false);
  const [selected, setSelected] = useState<ReviewerSubmission | null>(null);
  const [patientNote, setPatientNote] = useState("");
  const [internalNote, setInternalNote] = useState("");
  const [recommend, setRecommend] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ["review-queue", priorityOnly],
    queryFn: async () =>
      (
        await api.get<Paginated<ReviewerSubmission>>("/assessments/review/queue", {
          params: { priority_only: priorityOnly, page_size: 50 },
        })
      ).data,
    refetchInterval: 20000,
  });

  const act = useMutation({
    mutationFn: (decision: string) =>
      api.post(`/assessments/review/${selected!.id}/action`, {
        decision,
        patient_note: patientNote || undefined,
        internal_note: internalNote || undefined,
        recommend_appointment: recommend,
      }),
    onSuccess: () => {
      toast.success("Review recorded.");
      setSelected(null);
      setPatientNote("");
      setInternalNote("");
      setRecommend(false);
      qc.invalidateQueries({ queryKey: ["review-queue"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const items = data?.items ?? [];

  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_24rem]">
      <div>
        <div className="mb-4 flex items-center gap-3">
          <label className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
            <input type="checkbox" checked={priorityOnly} onChange={(e) => setPriorityOnly(e.target.checked)} />
            Priority only
          </label>
          <span className="text-sm text-slate-400">{items.length} in queue</span>
        </div>

        {isLoading ? (
          <div className="space-y-3">
            {[0, 1, 2].map((i) => (
              <div key={i} className="skeleton h-20" />
            ))}
          </div>
        ) : items.length === 0 ? (
          <div className="card text-center text-sm text-slate-500">The review queue is empty. 🎉</div>
        ) : (
          <div className="space-y-3">
            {items.map((s) => (
              <button
                key={s.id}
                onClick={() => setSelected(s)}
                className={cn(
                  "card w-full text-left transition hover:shadow-glow",
                  selected?.id === s.id && "ring-2 ring-soft-400",
                )}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    {s.priority_flag && <Flag className="h-4 w-4 text-rose-500" />}
                    <span className="font-semibold text-brand-900 dark:text-white">
                      Submission #{s.id}
                    </span>
                  </div>
                  <span className={cn("badge capitalize", s.severity ? SEVERITY_COLORS[s.severity] : "")}>
                    {s.severity?.replace(/_/g, " ") ?? "—"}
                  </span>
                </div>
                <div className="mt-2 flex items-center justify-between text-xs text-slate-500">
                  <span>Patient #{s.patient_id}</span>
                  <span>{s.submitted_at && formatDateTime(s.submitted_at)}</span>
                </div>
                <div className="mt-2 flex items-center gap-3 text-xs">
                  <span className="badge bg-cloud-200 capitalize text-slate-600">
                    {s.status.replace(/_/g, " ")}
                  </span>
                  <span className="text-slate-400">Score: {s.normalized_score ?? "—"}/100</span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      <aside className="h-fit lg:sticky lg:top-24">
        {selected ? (
          <div className="card">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-brand-900 dark:text-white">Review #{selected.id}</h3>
              <button onClick={() => downloadReport(selected.id)} className="btn-ghost text-sm">
                <Download className="h-4 w-4" /> PDF
              </button>
            </div>

            {selected.priority_flag && (
              <div className="mt-3 flex items-center gap-2 rounded-lg bg-rose-50 p-2.5 text-xs text-rose-700 dark:bg-rose-500/10">
                <AlertTriangle className="h-4 w-4" /> Priority: elevated indicators detected.
              </div>
            )}

            <dl className="mt-4 space-y-1.5 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-500">Score</dt>
                <dd className="font-medium">{selected.normalized_score}/100</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Severity</dt>
                <dd className="font-medium capitalize">{selected.severity?.replace(/_/g, " ")}</dd>
              </div>
            </dl>

            {Object.keys(selected.dimension_scores ?? {}).length > 0 && (
              <div className="mt-3">
                <p className="text-xs font-semibold uppercase text-slate-400">Sub-scales</p>
                <div className="mt-2 space-y-1">
                  {Object.entries(selected.dimension_scores).map(([k, v]) => (
                    <div key={k} className="flex items-center gap-2 text-xs">
                      <span className="w-24 capitalize text-slate-500">{k}</span>
                      <div className="h-1.5 flex-1 rounded-full bg-cloud-200 dark:bg-slate-700">
                        <div className="h-full rounded-full bg-soft-500" style={{ width: `${(v / 5) * 100}%` }} />
                      </div>
                      <span className="w-8 text-right text-slate-400">{v.toFixed(1)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="mt-4 space-y-3">
              <div>
                <label className="label">Note to patient (released on approval)</label>
                <textarea value={patientNote} onChange={(e) => setPatientNote(e.target.value)} rows={3} className="input" />
              </div>
              <div>
                <label className="label">Internal note (staff only)</label>
                <textarea value={internalNote} onChange={(e) => setInternalNote(e.target.value)} rows={2} className="input" />
              </div>
              <label className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
                <input type="checkbox" checked={recommend} onChange={(e) => setRecommend(e.target.checked)} />
                Recommend booking an appointment
              </label>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-2">
              <button onClick={() => act.mutate("approve")} disabled={act.isPending} className="btn-accent">
                Approve &amp; release
              </button>
              <button onClick={() => act.mutate("request_info")} disabled={act.isPending} className="btn-outline">
                Request info
              </button>
              <button onClick={() => act.mutate("comment")} disabled={act.isPending} className="btn-ghost">
                Add comment
              </button>
              <button onClick={() => act.mutate("reject")} disabled={act.isPending} className="btn-ghost text-rose-600">
                Reject
              </button>
            </div>

            {selected.reviews?.length > 0 && (
              <div className="mt-4 border-t border-cloud-200 pt-3 dark:border-slate-800">
                <p className="text-xs font-semibold uppercase text-slate-400">History</p>
                {selected.reviews.map((r) => (
                  <p key={r.id} className="mt-1 text-xs text-slate-500">
                    <span className="capitalize">{r.decision.replace(/_/g, " ")}</span> ·{" "}
                    {formatDateTime(r.created_at)}
                  </p>
                ))}
              </div>
            )}
          </div>
        ) : (
          <div className="card text-center text-sm text-slate-400">
            Select a submission from the queue to review.
          </div>
        )}
      </aside>
    </div>
  );
}

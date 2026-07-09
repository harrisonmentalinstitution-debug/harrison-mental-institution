"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { Appointment } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

export default function TherapistAppointments() {
  const qc = useQueryClient();
  const user = useAuth((s) => s.user);
  const { data: appointments = [] } = useQuery({
    queryKey: ["therapist-appointments"],
    queryFn: async () => (await api.get<Appointment[]>("/appointments")).data,
  });

  const setStatus = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) =>
      api.patch(`/appointments/${id}/status`, { status }),
    onSuccess: () => {
      toast.success("Appointment updated.");
      qc.invalidateQueries({ queryKey: ["therapist-appointments"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const mine = appointments
    .filter((a) => a.therapist_id === user?.id)
    .sort((a, b) => +new Date(b.scheduled_start) - +new Date(a.scheduled_start));

  return (
    <div>
      <PageIntro title="Appointments" description="Manage your patient sessions." />
      <div className="space-y-3">
        {mine.map((a) => (
          <div key={a.id} className="card flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="font-semibold capitalize text-brand-900 dark:text-white">
                {a.appointment_type.replace("_", " ")} · Patient #{a.patient_id}
              </p>
              <p className="text-sm text-slate-500">{formatDateTime(a.scheduled_start)}</p>
              {a.reason && <p className="mt-1 text-xs text-slate-400">{a.reason}</p>}
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="badge bg-brand-50 capitalize text-brand-700 dark:bg-white/5">{a.status}</span>
              {a.status === "requested" && (
                <button onClick={() => setStatus.mutate({ id: a.id, status: "confirmed" })} className="btn-accent">
                  Confirm
                </button>
              )}
              {a.status === "confirmed" && (
                <button onClick={() => setStatus.mutate({ id: a.id, status: "completed" })} className="btn-outline">
                  Mark completed
                </button>
              )}
              {["requested", "confirmed"].includes(a.status) && (
                <button onClick={() => setStatus.mutate({ id: a.id, status: "cancelled" })} className="btn-ghost text-rose-600">
                  Cancel
                </button>
              )}
            </div>
          </div>
        ))}
        {mine.length === 0 && <p className="text-sm text-slate-500">No appointments yet.</p>}
      </div>
    </div>
  );
}

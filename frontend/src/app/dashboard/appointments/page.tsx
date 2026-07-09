"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Video } from "lucide-react";
import Link from "next/link";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import type { Appointment } from "@/lib/types";
import { currency, formatDateTime } from "@/lib/utils";

export default function PatientAppointments() {
  const qc = useQueryClient();
  const { data: appointments = [], isLoading } = useQuery({
    queryKey: ["my-appointments"],
    queryFn: async () => (await api.get<Appointment[]>("/appointments")).data,
  });

  const cancel = useMutation({
    mutationFn: (id: number) =>
      api.patch(`/appointments/${id}/status`, { status: "cancelled", cancelled_reason: "Cancelled by patient" }),
    onSuccess: () => {
      toast.success("Appointment cancelled.");
      qc.invalidateQueries({ queryKey: ["my-appointments"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const pay = useMutation({
    mutationFn: async (appt: Appointment) => {
      const { data } = await api.post("/payments/checkout", {
        provider: "stripe",
        appointment_id: appt.id,
      });
      await api.post(`/payments/confirm/${data.reference}`);
    },
    onSuccess: () => {
      toast.success("Payment recorded. Thank you!");
      qc.invalidateQueries({ queryKey: ["my-appointments"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const upcoming = appointments.filter(
    (a) => new Date(a.scheduled_start) > new Date() && a.status !== "cancelled",
  );
  const past = appointments.filter(
    (a) => new Date(a.scheduled_start) <= new Date() || a.status === "cancelled",
  );

  return (
    <div>
      <PageIntro title="My appointments" description="Manage your upcoming and past sessions." />
      <Link href="/book" className="btn-accent mb-6">
        Book new appointment
      </Link>

      {isLoading ? (
        <div className="skeleton h-32" />
      ) : (
        <>
          <h3 className="mb-3 text-sm font-semibold uppercase tracking-widest text-soft-600">Upcoming</h3>
          <div className="space-y-3">
            {upcoming.map((a) => (
              <div key={a.id} className="card flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="font-semibold capitalize text-brand-900 dark:text-white">
                    {a.appointment_type.replace("_", " ")} session
                  </p>
                  <p className="text-sm text-slate-500">{formatDateTime(a.scheduled_start)}</p>
                  {a.reason && <p className="mt-1 text-xs text-slate-400">{a.reason}</p>}
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="badge bg-brand-50 capitalize text-brand-700 dark:bg-white/5 dark:text-brand-200">
                    {a.status}
                  </span>
                  {a.appointment_type === "online" && a.video_room_url && a.status === "confirmed" && (
                    <a href={a.video_room_url} target="_blank" rel="noreferrer" className="btn-accent">
                      <Video className="h-4 w-4" /> Join
                    </a>
                  )}
                  {!a.is_paid && (
                    <button onClick={() => pay.mutate(a)} className="btn-outline">
                      Pay {currency(a.price)}
                    </button>
                  )}
                  <button onClick={() => cancel.mutate(a.id)} className="btn-ghost text-rose-600">
                    Cancel
                  </button>
                </div>
              </div>
            ))}
            {upcoming.length === 0 && <p className="text-sm text-slate-500">No upcoming appointments.</p>}
          </div>

          <h3 className="mb-3 mt-8 text-sm font-semibold uppercase tracking-widest text-soft-600">History</h3>
          <div className="space-y-3">
            {past.map((a) => (
              <div key={a.id} className="card flex items-center justify-between opacity-80">
                <div>
                  <p className="font-medium capitalize text-brand-900 dark:text-white">
                    {a.appointment_type.replace("_", " ")} session
                  </p>
                  <p className="text-sm text-slate-500">{formatDateTime(a.scheduled_start)}</p>
                </div>
                <span className="badge bg-cloud-200 capitalize text-slate-600">{a.status}</span>
              </div>
            ))}
            {past.length === 0 && <p className="text-sm text-slate-500">No past appointments.</p>}
          </div>
        </>
      )}
    </div>
  );
}

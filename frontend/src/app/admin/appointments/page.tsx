"use client";
import { useQuery } from "@tanstack/react-query";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api } from "@/lib/api";
import type { Appointment } from "@/lib/types";
import { currency, formatDateTime } from "@/lib/utils";

export default function AdminAppointments() {
  const { data: appointments = [] } = useQuery({
    queryKey: ["admin-appointments"],
    queryFn: async () => (await api.get<Appointment[]>("/appointments")).data,
  });

  return (
    <div>
      <PageIntro title="Appointments" description="All appointments across the clinic." />
      <div className="card overflow-x-auto p-0">
        <table className="w-full text-sm">
          <thead className="border-b border-cloud-200 text-left text-xs uppercase text-slate-400 dark:border-slate-800">
            <tr>
              <th className="px-4 py-3">When</th>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">Patient</th>
              <th className="px-4 py-3">Therapist</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Fee</th>
            </tr>
          </thead>
          <tbody>
            {appointments.map((a) => (
              <tr key={a.id} className="border-b border-cloud-100 dark:border-slate-800/50">
                <td className="px-4 py-3">{formatDateTime(a.scheduled_start)}</td>
                <td className="px-4 py-3 capitalize">{a.appointment_type.replace("_", " ")}</td>
                <td className="px-4 py-3">#{a.patient_id}</td>
                <td className="px-4 py-3">#{a.therapist_id}</td>
                <td className="px-4 py-3">
                  <span className="badge bg-brand-50 capitalize text-brand-700 dark:bg-white/5">{a.status}</span>
                </td>
                <td className="px-4 py-3">{currency(a.price)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {appointments.length === 0 && <p className="p-6 text-center text-sm text-slate-400">No appointments.</p>}
      </div>
    </div>
  );
}

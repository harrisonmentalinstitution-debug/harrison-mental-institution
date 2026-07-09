"use client";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { PageIntro, StatCard } from "@/components/dashboard/dashboard-shell";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { Appointment, Paginated, ReviewerSubmission } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

export default function TherapistOverview() {
  const user = useAuth((s) => s.user);
  const { data: appointments = [] } = useQuery({
    queryKey: ["therapist-appointments"],
    queryFn: async () => (await api.get<Appointment[]>("/appointments")).data,
  });
  const { data: queue } = useQuery({
    queryKey: ["review-queue-count"],
    queryFn: async () =>
      (await api.get<Paginated<ReviewerSubmission>>("/assessments/review/queue", { params: { page_size: 100 } })).data,
  });

  const today = appointments.filter(
    (a) => new Date(a.scheduled_start).toDateString() === new Date().toDateString(),
  );
  const upcoming = appointments
    .filter((a) => new Date(a.scheduled_start) > new Date() && a.therapist_id === user?.id)
    .sort((a, b) => +new Date(a.scheduled_start) - +new Date(b.scheduled_start));

  return (
    <div>
      <PageIntro title={`Good day, ${user?.first_name}`} description="Your clinical overview." />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Today's sessions" value={today.length} accent="brand" />
        <StatCard label="Upcoming sessions" value={upcoming.length} accent="soft" />
        <StatCard label="Pending reviews" value={queue?.total ?? 0} accent="amber" />
        <StatCard label="Priority reviews" value={queue?.items.filter((i) => i.priority_flag).length ?? 0} accent="rose" />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div className="card">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-brand-900 dark:text-white">Upcoming sessions</h3>
            <Link href="/therapist/appointments" className="text-sm font-medium text-soft-600">
              View all
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {upcoming.slice(0, 5).map((a) => (
              <div key={a.id} className="flex items-center justify-between rounded-xl bg-cloud-50 p-3 dark:bg-slate-800/50">
                <div>
                  <p className="text-sm font-medium capitalize text-brand-900 dark:text-white">
                    {a.appointment_type.replace("_", " ")} · Patient #{a.patient_id}
                  </p>
                  <p className="text-xs text-slate-500">{formatDateTime(a.scheduled_start)}</p>
                </div>
                <span className="badge bg-brand-50 capitalize text-brand-700 dark:bg-white/5">{a.status}</span>
              </div>
            ))}
            {upcoming.length === 0 && <p className="text-sm text-slate-500">No upcoming sessions.</p>}
          </div>
        </div>

        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Review center</h3>
          <p className="mt-2 text-sm text-slate-500">
            {queue?.total ?? 0} assessment{(queue?.total ?? 0) === 1 ? "" : "s"} awaiting your
            review before release to patients.
          </p>
          <Link href="/therapist/review" className="btn-accent mt-4">
            Go to review center
          </Link>
        </div>
      </div>
    </div>
  );
}

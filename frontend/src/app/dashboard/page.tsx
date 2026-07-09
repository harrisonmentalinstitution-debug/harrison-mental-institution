"use client";
import { useQuery } from "@tanstack/react-query";
import { ArrowRight, CalendarDays, ClipboardList, Smile } from "lucide-react";
import Link from "next/link";

import { PageIntro, StatCard } from "@/components/dashboard/dashboard-shell";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { Appointment, PatientSubmission } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

export default function PatientOverview() {
  const user = useAuth((s) => s.user);

  const { data: submissions = [] } = useQuery({
    queryKey: ["my-submissions"],
    queryFn: async () => (await api.get<PatientSubmission[]>("/assessments/submissions/mine")).data,
  });
  const { data: appointments = [] } = useQuery({
    queryKey: ["my-appointments"],
    queryFn: async () => (await api.get<Appointment[]>("/appointments")).data,
  });

  const upcoming = appointments
    .filter((a) => new Date(a.scheduled_start) > new Date() && a.status !== "cancelled")
    .sort((a, b) => +new Date(a.scheduled_start) - +new Date(b.scheduled_start));
  const pending = submissions.filter((s) => ["submitted", "under_review", "info_requested"].includes(s.status));
  const approved = submissions.filter((s) => s.status === "approved");

  return (
    <div>
      <PageIntro
        title={`Welcome back, ${user?.first_name} 👋`}
        description="Here's a snapshot of your care journey."
      />

      {!user?.is_email_verified && (
        <div className="mb-6 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-200">
          Please verify your email address to unlock all features. Check your inbox for the
          verification link.
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Upcoming appointments" value={upcoming.length} accent="brand" />
        <StatCard label="Reports ready" value={approved.length} accent="soft" />
        <StatCard label="Awaiting review" value={pending.length} accent="amber" />
        <StatCard label="Total screenings" value={submissions.length} accent="brand" />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div className="card">
          <div className="flex items-center justify-between">
            <h3 className="flex items-center gap-2 font-semibold text-brand-900 dark:text-white">
              <CalendarDays className="h-5 w-5 text-soft-500" /> Upcoming appointments
            </h3>
            <Link href="/dashboard/appointments" className="text-sm font-medium text-soft-600">
              View all
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {upcoming.slice(0, 3).map((a) => (
              <div key={a.id} className="flex items-center justify-between rounded-xl bg-cloud-50 p-3 dark:bg-slate-800/50">
                <div>
                  <p className="text-sm font-medium capitalize text-brand-900 dark:text-white">
                    {a.appointment_type.replace("_", " ")} session
                  </p>
                  <p className="text-xs text-slate-500">{formatDateTime(a.scheduled_start)}</p>
                </div>
                <span className="badge bg-brand-50 capitalize text-brand-700 dark:bg-white/5 dark:text-brand-200">
                  {a.status}
                </span>
              </div>
            ))}
            {upcoming.length === 0 && (
              <div className="rounded-xl bg-cloud-50 p-4 text-sm text-slate-500 dark:bg-slate-800/50">
                No upcoming appointments.{" "}
                <Link href="/book" className="font-medium text-soft-600">
                  Book one now
                </Link>
                .
              </div>
            )}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <h3 className="flex items-center gap-2 font-semibold text-brand-900 dark:text-white">
              <ClipboardList className="h-5 w-5 text-soft-500" /> Assessments
            </h3>
            <Link href="/dashboard/assessments" className="text-sm font-medium text-soft-600">
              View all
            </Link>
          </div>
          <div className="mt-4 space-y-3">
            {submissions.slice(0, 3).map((s) => (
              <div key={s.id} className="flex items-center justify-between rounded-xl bg-cloud-50 p-3 dark:bg-slate-800/50">
                <p className="text-sm font-medium text-brand-900 dark:text-white">Screening #{s.id}</p>
                <span
                  className={`badge capitalize ${
                    s.status === "approved"
                      ? "bg-soft-100 text-soft-700"
                      : s.status === "rejected"
                        ? "bg-rose-100 text-rose-700"
                        : "bg-amber-100 text-amber-700"
                  }`}
                >
                  {s.status.replace("_", " ")}
                </span>
              </div>
            ))}
            {submissions.length === 0 && (
              <div className="rounded-xl bg-cloud-50 p-4 text-sm text-slate-500 dark:bg-slate-800/50">
                You haven&apos;t taken a screening yet.{" "}
                <Link href="/assessments" className="font-medium text-soft-600">
                  Start one
                </Link>
                .
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="mt-6 flex flex-wrap gap-3">
        <Link href="/assessments" className="btn-accent">
          <ClipboardList className="h-4 w-4" /> Take a screening
        </Link>
        <Link href="/book" className="btn-outline">
          <CalendarDays className="h-4 w-4" /> Book appointment
        </Link>
        <Link href="/dashboard/mood" className="btn-outline">
          <Smile className="h-4 w-4" /> Log mood <ArrowRight className="h-4 w-4" />
        </Link>
      </div>
    </div>
  );
}

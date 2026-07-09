"use client";
import { CalendarDays, Loader2, Video } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useState } from "react";
import { toast } from "sonner";

import { SectionHeading } from "@/components/marketing/section-heading";
import { api, apiError, tokenStore } from "@/lib/api";
import type { Service, User } from "@/lib/types";
import { currency, formatDateTime, initials } from "@/lib/utils";

interface Slot {
  start: string;
  end: string;
  available: boolean;
}

export default function BookPage() {
  return (
    <Suspense fallback={null}>
      <BookFlow />
    </Suspense>
  );
}

function BookFlow() {
  const router = useRouter();
  const params = useSearchParams();
  const [specialists, setSpecialists] = useState<User[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [therapistId, setTherapistId] = useState<number | null>(null);
  const [serviceSlug, setServiceSlug] = useState<string>(params.get("service") ?? "");
  const [type, setType] = useState<"online" | "in_person" | "home_visit">("online");
  const [date, setDate] = useState<string>(() => new Date().toISOString().slice(0, 10));
  const [slots, setSlots] = useState<Slot[]>([]);
  const [slot, setSlot] = useState<Slot | null>(null);
  const [reason, setReason] = useState("");
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [booking, setBooking] = useState(false);

  useEffect(() => {
    Promise.all([api.get<User[]>("/specialists"), api.get<Service[]>("/services")]).then(
      ([s, sv]) => {
        setSpecialists(s.data);
        setServices(sv.data);
        const preselect = params.get("therapist");
        if (preselect) setTherapistId(Number(preselect));
        else if (s.data[0]) setTherapistId(s.data[0].id);
      },
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!therapistId) return;
    setLoadingSlots(true);
    setSlot(null);
    const iso = new Date(`${date}T00:00:00Z`).toISOString();
    api
      .get<Slot[]>(`/appointments/availability/${therapistId}`, { params: { day: iso } })
      .then((r) => setSlots(r.data))
      .catch(() => setSlots([]))
      .finally(() => setLoadingSlots(false));
  }, [therapistId, date]);

  const selectedTherapist = useMemo(
    () => specialists.find((s) => s.id === therapistId),
    [specialists, therapistId],
  );

  async function book() {
    if (!tokenStore.access) {
      router.push("/login?next=/book");
      return;
    }
    if (!therapistId || !slot) {
      toast.error("Please choose a specialist and time slot.");
      return;
    }
    setBooking(true);
    try {
      const svc = services.find((s) => s.slug === serviceSlug);
      const { data } = await api.post("/appointments", {
        therapist_id: therapistId,
        service_id: svc?.id ?? null,
        appointment_type: type,
        scheduled_start: slot.start,
        duration_minutes: 60,
        reason,
      });
      toast.success("Appointment requested! You'll be notified once confirmed.");
      router.push(`/dashboard/appointments?new=${data.id}`);
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setBooking(false);
    }
  }

  return (
    <div className="container-page py-16">
      <SectionHeading eyebrow="Book Appointment" title="Schedule your session" />

      <div className="mt-10 grid gap-8 lg:grid-cols-[1fr_22rem]">
        <div className="space-y-6">
          <div className="card">
            <label className="label">Choose a specialist</label>
            <div className="grid gap-3 sm:grid-cols-2">
              {specialists.map((s) => (
                <button
                  key={s.id}
                  onClick={() => setTherapistId(s.id)}
                  className={`flex items-center gap-3 rounded-xl border p-3 text-left transition ${
                    therapistId === s.id
                      ? "border-soft-500 bg-soft-50 dark:bg-soft-500/10"
                      : "border-cloud-300 hover:border-soft-300 dark:border-slate-700"
                  }`}
                >
                  <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-brand-800 text-sm font-semibold text-white">
                    {initials(s.first_name, s.last_name)}
                  </span>
                  <span>
                    <span className="block text-sm font-semibold text-brand-900 dark:text-white">
                      {s.first_name} {s.last_name}
                    </span>
                    <span className="block text-xs text-slate-500">{s.therapist_profile?.title}</span>
                  </span>
                </button>
              ))}
            </div>
          </div>

          <div className="card grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label">Service (optional)</label>
              <select value={serviceSlug} onChange={(e) => setServiceSlug(e.target.value)} className="input">
                <option value="">General consultation</option>
                {services.map((s) => (
                  <option key={s.id} value={s.slug}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Session type</label>
              <select value={type} onChange={(e) => setType(e.target.value as typeof type)} className="input">
                <option value="online">Online video</option>
                <option value="in_person">In-person</option>
                <option value="home_visit">Home visit</option>
              </select>
            </div>
            <div>
              <label className="label">Date</label>
              <input
                type="date"
                value={date}
                min={new Date().toISOString().slice(0, 10)}
                onChange={(e) => setDate(e.target.value)}
                className="input"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="label">Reason for visit (optional)</label>
              <textarea value={reason} onChange={(e) => setReason(e.target.value)} rows={3} className="input" />
            </div>
          </div>

          <div className="card">
            <label className="label flex items-center gap-2">
              <CalendarDays className="h-4 w-4" /> Available times
            </label>
            {loadingSlots ? (
              <div className="flex h-24 items-center justify-center">
                <Loader2 className="h-6 w-6 animate-spin text-soft-500" />
              </div>
            ) : slots.length === 0 ? (
              <p className="text-sm text-slate-500">No availability on this day. Try another date.</p>
            ) : (
              <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
                {slots.map((s) => (
                  <button
                    key={s.start}
                    disabled={!s.available}
                    onClick={() => setSlot(s)}
                    className={`rounded-lg border px-2 py-2 text-sm transition ${
                      slot?.start === s.start
                        ? "border-soft-500 bg-soft-500 text-white"
                        : s.available
                          ? "border-cloud-300 hover:border-soft-300 dark:border-slate-700"
                          : "cursor-not-allowed border-cloud-200 text-slate-300 line-through dark:border-slate-800"
                    }`}
                  >
                    {new Date(s.start).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        <aside className="h-fit lg:sticky lg:top-24">
          <div className="card">
            <h3 className="text-lg font-semibold text-brand-900 dark:text-white">Summary</h3>
            <dl className="mt-4 space-y-2 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-500">Specialist</dt>
                <dd className="font-medium">
                  {selectedTherapist ? `${selectedTherapist.first_name} ${selectedTherapist.last_name}` : "—"}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Type</dt>
                <dd className="flex items-center gap-1 font-medium capitalize">
                  {type === "online" && <Video className="h-4 w-4" />} {type.replace("_", " ")}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Time</dt>
                <dd className="font-medium">{slot ? formatDateTime(slot.start) : "—"}</dd>
              </div>
              <div className="flex justify-between border-t border-cloud-200 pt-2 dark:border-slate-800">
                <dt className="text-slate-500">Fee</dt>
                <dd className="font-semibold text-brand-900 dark:text-white">
                  {currency(selectedTherapist?.therapist_profile?.session_fee ?? 0)}
                </dd>
              </div>
            </dl>
            <button onClick={book} disabled={booking || !slot} className="btn-accent mt-5 w-full">
              {booking ? "Booking…" : "Confirm booking"}
            </button>
            <p className="mt-3 text-xs text-slate-500">
              You&apos;ll be able to pay securely after your appointment is confirmed.
            </p>
          </div>
        </aside>
      </div>
    </div>
  );
}

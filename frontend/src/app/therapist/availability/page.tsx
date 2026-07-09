"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

interface Slot {
  id: number;
  weekday: number;
  start_time: string;
  end_time: string;
  slot_minutes: number;
  is_active: boolean;
}

export default function AvailabilityPage() {
  const qc = useQueryClient();
  const [form, setForm] = useState({ weekday: 0, start_time: "09:00", end_time: "17:00", slot_minutes: 60 });

  const { data: slots = [] } = useQuery({
    queryKey: ["availability"],
    queryFn: async () => (await api.get<Slot[]>("/appointments/me/availability")).data,
  });

  const add = useMutation({
    mutationFn: () => api.post("/appointments/me/availability", form),
    onSuccess: () => {
      toast.success("Availability added.");
      qc.invalidateQueries({ queryKey: ["availability"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const remove = useMutation({
    mutationFn: (id: number) => api.delete(`/appointments/me/availability/${id}`),
    onSuccess: () => {
      toast.success("Removed.");
      qc.invalidateQueries({ queryKey: ["availability"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  return (
    <div className="max-w-3xl">
      <PageIntro title="Availability" description="Set your weekly recurring availability for bookings." />

      <div className="card">
        <div className="grid gap-3 sm:grid-cols-4">
          <div>
            <label className="label">Day</label>
            <select
              value={form.weekday}
              onChange={(e) => setForm({ ...form, weekday: Number(e.target.value) })}
              className="input"
            >
              {DAYS.map((d, i) => (
                <option key={d} value={i}>
                  {d}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Start</label>
            <input type="time" value={form.start_time} onChange={(e) => setForm({ ...form, start_time: e.target.value })} className="input" />
          </div>
          <div>
            <label className="label">End</label>
            <input type="time" value={form.end_time} onChange={(e) => setForm({ ...form, end_time: e.target.value })} className="input" />
          </div>
          <div>
            <label className="label">Slot (min)</label>
            <input
              type="number"
              value={form.slot_minutes}
              onChange={(e) => setForm({ ...form, slot_minutes: Number(e.target.value) })}
              className="input"
            />
          </div>
        </div>
        <button onClick={() => add.mutate()} className="btn-accent mt-4">
          Add availability
        </button>
      </div>

      <div className="mt-6 space-y-2">
        {slots.map((s) => (
          <div key={s.id} className="card flex items-center justify-between py-3">
            <div className="text-sm">
              <span className="font-medium text-brand-900 dark:text-white">{DAYS[s.weekday]}</span>{" "}
              <span className="text-slate-500">
                {s.start_time.slice(0, 5)}–{s.end_time.slice(0, 5)} · {s.slot_minutes} min slots
              </span>
            </div>
            <button onClick={() => remove.mutate(s.id)} className="text-rose-500 hover:text-rose-600">
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
        {slots.length === 0 && <p className="text-sm text-slate-500">No availability set yet.</p>}
      </div>
    </div>
  );
}

"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import { formatDate } from "@/lib/utils";

const MOODS = [
  { value: 1, emoji: "😞", label: "Very low" },
  { value: 2, emoji: "🙁", label: "Low" },
  { value: 3, emoji: "😐", label: "Neutral" },
  { value: 4, emoji: "🙂", label: "Good" },
  { value: 5, emoji: "😄", label: "Very good" },
];

interface MoodEntry {
  id: number;
  mood: number;
  note: string | null;
  entry_date: string;
}
interface JournalEntry {
  id: number;
  title: string;
  content: string;
  created_at: string;
}

export default function MoodJournalPage() {
  const qc = useQueryClient();
  const [mood, setMood] = useState<number | null>(null);
  const [note, setNote] = useState("");
  const [journal, setJournal] = useState({ title: "", content: "" });

  const { data: moods = [] } = useQuery({
    queryKey: ["moods"],
    queryFn: async () => (await api.get<MoodEntry[]>("/clinical/mood")).data,
  });
  const { data: journals = [] } = useQuery({
    queryKey: ["journals"],
    queryFn: async () => (await api.get<JournalEntry[]>("/clinical/journal")).data,
  });

  const addMood = useMutation({
    mutationFn: () => api.post("/clinical/mood", { mood, note }),
    onSuccess: () => {
      toast.success("Mood logged.");
      setMood(null);
      setNote("");
      qc.invalidateQueries({ queryKey: ["moods"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const addJournal = useMutation({
    mutationFn: () => api.post("/clinical/journal", journal),
    onSuccess: () => {
      toast.success("Journal entry saved.");
      setJournal({ title: "", content: "" });
      qc.invalidateQueries({ queryKey: ["journals"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  return (
    <div>
      <PageIntro title="Mood & Journal" description="Track how you feel and reflect privately." />

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">How are you feeling?</h3>
          <div className="mt-4 flex justify-between">
            {MOODS.map((m) => (
              <button
                key={m.value}
                onClick={() => setMood(m.value)}
                className={`flex flex-col items-center gap-1 rounded-xl px-3 py-2 transition ${
                  mood === m.value ? "bg-soft-100 dark:bg-soft-500/10" : "hover:bg-cloud-100 dark:hover:bg-white/5"
                }`}
              >
                <span className="text-2xl">{m.emoji}</span>
                <span className="text-[11px] text-slate-500">{m.label}</span>
              </button>
            ))}
          </div>
          <textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            placeholder="Add a note (optional)…"
            rows={3}
            className="input mt-4"
          />
          <button
            onClick={() => addMood.mutate()}
            disabled={!mood || addMood.isPending}
            className="btn-accent mt-3 w-full"
          >
            Log mood
          </button>

          <div className="mt-6 space-y-2">
            {moods.slice(0, 6).map((m) => (
              <div key={m.id} className="flex items-center gap-3 rounded-lg bg-cloud-50 p-2.5 text-sm dark:bg-slate-800/50">
                <span className="text-xl">{MOODS.find((x) => x.value === m.mood)?.emoji}</span>
                <span className="flex-1 text-slate-600 dark:text-slate-300">{m.note || "—"}</span>
                <span className="text-xs text-slate-400">{formatDate(m.entry_date)}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Journal</h3>
          <input
            value={journal.title}
            onChange={(e) => setJournal({ ...journal, title: e.target.value })}
            placeholder="Title"
            className="input mt-4"
          />
          <textarea
            value={journal.content}
            onChange={(e) => setJournal({ ...journal, content: e.target.value })}
            placeholder="Write your thoughts…"
            rows={5}
            className="input mt-3"
          />
          <button
            onClick={() => addJournal.mutate()}
            disabled={!journal.content || addJournal.isPending}
            className="btn-accent mt-3 w-full"
          >
            Save entry
          </button>

          <div className="mt-6 space-y-2">
            {journals.slice(0, 5).map((j) => (
              <details key={j.id} className="rounded-lg bg-cloud-50 p-3 dark:bg-slate-800/50">
                <summary className="cursor-pointer text-sm font-medium text-brand-900 dark:text-white">
                  {j.title || "Untitled"}{" "}
                  <span className="text-xs font-normal text-slate-400">{formatDate(j.created_at)}</span>
                </summary>
                <p className="mt-2 whitespace-pre-line text-sm text-slate-600 dark:text-slate-300">
                  {j.content}
                </p>
              </details>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

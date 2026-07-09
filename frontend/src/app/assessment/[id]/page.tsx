"use client";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowLeft, ArrowRight, CheckCircle2, Loader2 } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { toast } from "sonner";

import { Logo } from "@/components/ui/logo";
import { api, apiError } from "@/lib/api";
import type { AssessmentQuestion, AssessmentTemplate, PatientSubmission } from "@/lib/types";
import { ASSESSMENT_DISCLAIMER } from "@/lib/utils";

const SCALE = [
  { value: 1, label: "Strongly Disagree" },
  { value: 2, label: "Disagree" },
  { value: 3, label: "Neutral" },
  { value: 4, label: "Agree" },
  { value: 5, label: "Strongly Agree" },
];

export default function AssessmentRunner() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [submission, setSubmission] = useState<PatientSubmission | null>(null);
  const [template, setTemplate] = useState<AssessmentTemplate | null>(null);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [index, setIndex] = useState(0);
  const [saving, setSaving] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [done, setDone] = useState(false);
  const saveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    (async () => {
      try {
        const sub = await api.get<PatientSubmission>(`/assessments/submissions/${id}`);
        setSubmission(sub.data);
        if (sub.data.status !== "in_progress" && sub.data.status !== "info_requested") {
          router.push("/dashboard/assessments");
          return;
        }
        const all = await api.get<AssessmentTemplate[]>("/assessments/templates");
        const slug = all.data.find((t) => t.id === sub.data.template_id)?.slug ?? "";
        const tpl = await api.get<AssessmentTemplate>(`/assessments/templates/${slug}`);
        setTemplate(tpl.data);
      } catch (e) {
        toast.error(apiError(e));
        router.push("/dashboard/assessments");
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const questions: AssessmentQuestion[] = template?.questions ?? [];
  const current = questions[index];
  const total = questions.length;
  const answeredCount = Object.keys(answers).length;
  const progress = total ? Math.round((answeredCount / total) * 100) : 0;

  const persist = useCallback(
    (next: Record<number, number>) => {
      if (saveTimer.current) clearTimeout(saveTimer.current);
      saveTimer.current = setTimeout(async () => {
        setSaving(true);
        try {
          await api.patch(`/assessments/submissions/${id}/save`, { answers: next });
        } catch {
          /* auto-save best-effort */
        } finally {
          setSaving(false);
        }
      }, 600);
    },
    [id],
  );

  function choose(value: number) {
    if (!current) return;
    const next = { ...answers, [current.id]: value };
    setAnswers(next);
    persist(next);
    if (index < total - 1) setTimeout(() => setIndex((i) => i + 1), 180);
  }

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (["1", "2", "3", "4", "5"].includes(e.key)) choose(Number(e.key));
      if (e.key === "ArrowRight" && index < total - 1) setIndex((i) => i + 1);
      if (e.key === "ArrowLeft" && index > 0) setIndex((i) => i - 1);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [index, total, answers, current]);

  async function submit() {
    if (answeredCount < total) {
      toast.error(`Please answer all ${total} statements first.`);
      return;
    }
    setSubmitting(true);
    try {
      await api.post(`/assessments/submissions/${id}/submit`, { answers });
      setDone(true);
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setSubmitting(false);
    }
  }

  if (!template || !submission) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-soft-500" />
      </div>
    );
  }

  if (done) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center px-4 text-center">
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-soft-100 text-soft-600">
          <CheckCircle2 className="h-10 w-10" />
        </div>
        <h1 className="mt-6 text-2xl font-semibold text-brand-900 dark:text-white">
          Thank you — your assessment has been submitted
        </h1>
        <p className="mt-3 max-w-md text-slate-600 dark:text-slate-300">
          A licensed reviewer will review your responses. You&apos;ll receive an email and a
          dashboard notification when your report is ready.
        </p>
        <p className="mt-4 max-w-md text-xs text-slate-500">{ASSESSMENT_DISCLAIMER}</p>
        <Link href="/dashboard/assessments" className="btn-accent mt-8">
          Go to my assessments
        </Link>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-cloud-200 bg-white/80 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
        <div className="container-page flex h-16 items-center justify-between">
          <Logo />
          <span className="text-sm text-slate-500">
            {saving ? "Saving…" : "Progress saved"}
          </span>
        </div>
        <div className="h-1 w-full bg-cloud-200 dark:bg-slate-800">
          <div
            className="h-full bg-gradient-to-r from-brand-700 to-soft-500 transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>
      </header>

      <main className="container-page flex flex-1 flex-col justify-center py-10">
        <div className="mx-auto w-full max-w-2xl">
          <div className="flex items-center justify-between text-sm text-slate-500">
            <span>{template.title}</span>
            <span>
              Question {index + 1} of {total}
            </span>
          </div>

          <AnimatePresence mode="wait">
            <motion.div
              key={current?.id}
              initial={{ opacity: 0, x: 30 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -30 }}
              transition={{ duration: 0.2 }}
              className="card mt-4"
            >
              <p className="text-xl font-medium text-brand-900 dark:text-white">{current?.text}</p>
              <div className="mt-6 space-y-2.5">
                {SCALE.map((s) => {
                  const selected = answers[current?.id] === s.value;
                  return (
                    <button
                      key={s.value}
                      onClick={() => choose(s.value)}
                      className={`flex w-full items-center justify-between rounded-xl border px-4 py-3.5 text-left text-sm font-medium transition ${
                        selected
                          ? "border-soft-500 bg-soft-50 text-soft-700 dark:bg-soft-500/10"
                          : "border-cloud-300 hover:border-soft-300 hover:bg-cloud-50 dark:border-slate-700 dark:hover:bg-white/5"
                      }`}
                    >
                      <span>{s.label}</span>
                      <span className="flex h-6 w-6 items-center justify-center rounded-full border text-xs text-slate-400">
                        {s.value}
                      </span>
                    </button>
                  );
                })}
              </div>
            </motion.div>
          </AnimatePresence>

          <div className="mt-6 flex items-center justify-between">
            <button
              onClick={() => setIndex((i) => Math.max(0, i - 1))}
              disabled={index === 0}
              className="btn-outline"
            >
              <ArrowLeft className="h-4 w-4" /> Previous
            </button>
            {index < total - 1 ? (
              <button onClick={() => setIndex((i) => Math.min(total - 1, i + 1))} className="btn-primary">
                Next <ArrowRight className="h-4 w-4" />
              </button>
            ) : (
              <button onClick={submit} disabled={submitting} className="btn-accent">
                {submitting ? "Submitting…" : "Submit for review"}
              </button>
            )}
          </div>
          <p className="mt-4 text-center text-xs text-slate-400">
            Tip: press keys 1–5 to answer, or use the arrow keys to navigate.
          </p>
        </div>
      </main>
    </div>
  );
}

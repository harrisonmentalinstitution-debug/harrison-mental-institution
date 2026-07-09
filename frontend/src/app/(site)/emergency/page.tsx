import { AlertTriangle, Phone } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Emergency Help" };

const LINES = [
  { label: "Emergency Services", number: "911", note: "Immediate danger or medical emergency" },
  { label: "988 Suicide & Crisis Lifeline", number: "988", note: "Free, confidential, 24/7 (US)" },
  { label: "Crisis Text Line", number: "Text HOME to 741741", note: "24/7 text support" },
  { label: "SAMHSA National Helpline", number: "1-800-662-4357", note: "Treatment referral & information" },
];

export default function EmergencyPage() {
  return (
    <div className="container-page py-16">
      <div className="mx-auto max-w-2xl">
        <div className="flex items-center gap-3 rounded-2xl bg-rose-50 p-5 text-rose-800 dark:bg-rose-500/10 dark:text-rose-200">
          <AlertTriangle className="h-8 w-8 shrink-0" />
          <p className="text-sm font-medium">
            If you or someone else is in immediate danger, call your local emergency number now.
            You are not alone — help is available.
          </p>
        </div>

        <h1 className="mt-10 text-3xl font-semibold tracking-tight text-brand-900 dark:text-white">
          Emergency &amp; crisis support
        </h1>
        <p className="mt-3 text-slate-600 dark:text-slate-300">
          These free crisis resources are available whenever you need them. Reaching out is a sign
          of strength.
        </p>

        <div className="mt-8 space-y-3">
          {LINES.map((l) => (
            <div key={l.label} className="card flex items-center gap-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-rose-100 text-rose-600 dark:bg-rose-500/15">
                <Phone className="h-6 w-6" />
              </div>
              <div className="flex-1">
                <p className="font-semibold text-brand-900 dark:text-white">{l.label}</p>
                <p className="text-sm text-slate-500">{l.note}</p>
              </div>
              <span className="text-lg font-semibold text-rose-600">{l.number}</span>
            </div>
          ))}
        </div>

        <p className="mt-8 text-sm text-slate-500">
          Harrison Mental Institution is not an emergency service. If this is a crisis, please use
          the resources above or contact local emergency services immediately.
        </p>
      </div>
    </div>
  );
}

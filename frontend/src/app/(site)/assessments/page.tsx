import { Clock, ClipboardList } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { DisclaimerBanner, SectionHeading } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";
import type { AssessmentTemplate } from "@/lib/types";
import { ASSESSMENT_DISCLAIMER } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Mental Health Assessments",
  description: "Free, confidential mental health screening tools reviewed by licensed clinicians.",
};

export default async function AssessmentsPage() {
  const templates = await serverFetch<AssessmentTemplate[]>("/assessments/templates", []);

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Assessment Center"
        title="Confidential mental health screenings"
        description="Take a short, calm questionnaire. Your responses are reviewed by a licensed professional before your report is released."
      />

      <div className="mt-8">
        <DisclaimerBanner text={ASSESSMENT_DISCLAIMER} />
      </div>

      <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {templates.map((t) => (
          <Link key={t.id} href={`/assessments/${t.slug}`} className="card group transition hover:-translate-y-1 hover:shadow-glow">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-brand-50 text-brand-700 dark:bg-white/5 dark:text-brand-200">
              <ClipboardList className="h-6 w-6" />
            </div>
            <h3 className="mt-4 text-lg font-semibold text-brand-900 dark:text-white">{t.title}</h3>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{t.subtitle}</p>
            <div className="mt-4 flex items-center gap-4 text-xs text-slate-500">
              <span className="flex items-center gap-1">
                <Clock className="h-3.5 w-3.5" /> ~{t.estimated_minutes} min
              </span>
              <span>{t.question_count} statements</span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

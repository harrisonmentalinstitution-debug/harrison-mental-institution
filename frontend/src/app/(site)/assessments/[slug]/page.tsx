import { CheckCircle2, Clock, ShieldCheck } from "lucide-react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { DisclaimerBanner } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";
import type { AssessmentTemplate } from "@/lib/types";
import { ASSESSMENT_DISCLAIMER } from "@/lib/utils";
import { StartAssessmentButton } from "./start-button";

export async function generateMetadata({ params }: { params: { slug: string } }): Promise<Metadata> {
  const t = await serverFetch<AssessmentTemplate | null>(`/assessments/templates/${params.slug}`, null);
  return { title: t?.title ?? "Assessment", description: t?.subtitle };
}

export default async function AssessmentIntro({ params }: { params: { slug: string } }) {
  const template = await serverFetch<AssessmentTemplate | null>(
    `/assessments/templates/${params.slug}`,
    null,
  );
  if (!template) notFound();

  return (
    <div className="container-page py-16">
      <div className="mx-auto max-w-2xl">
        <p className="text-xs font-semibold uppercase tracking-widest text-soft-600">
          {template.category}
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-brand-900 dark:text-white sm:text-4xl">
          {template.title}
        </h1>
        <p className="mt-3 text-lg text-slate-600 dark:text-slate-300">{template.subtitle}</p>

        <div className="mt-6 flex flex-wrap gap-4 text-sm text-slate-500">
          <span className="flex items-center gap-1.5">
            <Clock className="h-4 w-4" /> ~{template.estimated_minutes} minutes
          </span>
          <span className="flex items-center gap-1.5">
            <CheckCircle2 className="h-4 w-4" /> {template.question_count} statements
          </span>
          <span className="flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4" /> Clinician-reviewed
          </span>
        </div>

        <div className="card mt-8">
          <h2 className="text-lg font-semibold text-brand-900 dark:text-white">Before you begin</h2>
          <ul className="mt-4 space-y-3 text-sm text-slate-600 dark:text-slate-300">
            <li className="flex gap-2">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-soft-500" />
              Answer honestly based on how you&apos;ve felt over the recent period. There are no right
              or wrong answers.
            </li>
            <li className="flex gap-2">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-soft-500" />
              Your progress saves automatically — you can pause and resume anytime.
            </li>
            <li className="flex gap-2">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-soft-500" />
              A licensed reviewer reviews your responses before your report is released to your
              dashboard.
            </li>
          </ul>
        </div>

        <div className="mt-6">
          <DisclaimerBanner text={ASSESSMENT_DISCLAIMER} />
        </div>

        <div className="mt-8">
          <StartAssessmentButton slug={template.slug} />
        </div>
      </div>
    </div>
  );
}

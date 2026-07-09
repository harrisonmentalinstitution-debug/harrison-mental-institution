import { Briefcase, MapPin } from "lucide-react";
import type { Metadata } from "next";

import { SectionHeading } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";
import { CareerApplyForm } from "./apply-form";

export const metadata: Metadata = { title: "Careers" };

interface Career {
  id: number;
  slug: string;
  title: string;
  department: string;
  location: string;
  employment_type: string;
  description: string;
  requirements: string[];
}

export default async function CareersPage() {
  const jobs = await serverFetch<Career[]>("/careers", []);

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Careers"
        title="Join our mission"
        description="Help us make compassionate mental health care accessible to everyone. Explore our open roles."
      />

      <div className="mt-12 space-y-5">
        {jobs.map((job) => (
          <div key={job.id} className="card">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-xl font-semibold text-brand-900 dark:text-white">{job.title}</h3>
                <div className="mt-1 flex flex-wrap items-center gap-3 text-sm text-slate-500">
                  <span className="flex items-center gap-1">
                    <Briefcase className="h-4 w-4" /> {job.department}
                  </span>
                  <span className="flex items-center gap-1">
                    <MapPin className="h-4 w-4" /> {job.location}
                  </span>
                  <span className="badge bg-soft-100 text-soft-700">{job.employment_type}</span>
                </div>
              </div>
            </div>
            <p className="mt-4 text-sm text-slate-600 dark:text-slate-300">{job.description}</p>
            {job.requirements.length > 0 && (
              <ul className="mt-3 list-inside list-disc text-sm text-slate-600 dark:text-slate-400">
                {job.requirements.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            )}
            <CareerApplyForm slug={job.slug} title={job.title} />
          </div>
        ))}
        {jobs.length === 0 && <p className="text-slate-500">No open positions at the moment. Check back soon.</p>}
      </div>
    </div>
  );
}

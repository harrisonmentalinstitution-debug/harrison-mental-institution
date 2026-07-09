import { BadgeCheck, Star } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { SectionHeading } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";
import type { User } from "@/lib/types";
import { currency, initials } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Meet Our Specialists",
  description: "Our licensed therapists, psychiatrists and psychologists.",
};

export default async function SpecialistsPage() {
  const specialists = await serverFetch<User[]>("/specialists", []);

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Our Team"
        title="Meet our specialists"
        description="Experienced, compassionate, licensed professionals ready to support you."
      />

      <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {specialists.map((s) => (
          <div key={s.id} className="card flex flex-col">
            <div className="flex items-center gap-4">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-800 text-lg font-semibold text-white">
                {initials(s.first_name, s.last_name)}
              </div>
              <div>
                <h3 className="flex items-center gap-1.5 text-lg font-semibold text-brand-900 dark:text-white">
                  {s.first_name} {s.last_name}
                  <BadgeCheck className="h-4 w-4 text-soft-500" />
                </h3>
                <p className="text-sm text-slate-500">{s.therapist_profile?.title}</p>
              </div>
            </div>
            <p className="mt-4 flex-1 text-sm text-slate-600 dark:text-slate-400">
              {s.therapist_profile?.headline}
            </p>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {s.therapist_profile?.specialties.slice(0, 3).map((sp) => (
                <span key={sp} className="badge bg-soft-100 text-soft-700 dark:bg-soft-500/15 dark:text-soft-300">
                  {sp.replace(/-/g, " ")}
                </span>
              ))}
            </div>
            <div className="mt-4 flex items-center justify-between border-t border-cloud-200 pt-4 text-sm dark:border-slate-800">
              <span className="flex items-center gap-1 text-amber-500">
                <Star className="h-4 w-4 fill-amber-400" /> {s.therapist_profile?.rating.toFixed(1)}
              </span>
              <span className="text-slate-500">{currency(s.therapist_profile?.session_fee ?? 0)}</span>
            </div>
            <Link href={`/book?therapist=${s.id}`} className="btn-accent mt-4 w-full">
              Book with {s.first_name}
            </Link>
          </div>
        ))}
        {specialists.length === 0 && (
          <p className="text-slate-500">Our team profiles are loading. Please check back shortly.</p>
        )}
      </div>
    </div>
  );
}

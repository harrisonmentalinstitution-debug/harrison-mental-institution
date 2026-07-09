import { Check } from "lucide-react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";

import { DisclaimerBanner } from "@/components/marketing/section-heading";
import { ServiceIcon } from "@/components/ui/icon";
import { serverFetch } from "@/lib/server";
import type { Service } from "@/lib/types";
import { ASSESSMENT_DISCLAIMER, currency } from "@/lib/utils";

export async function generateMetadata({ params }: { params: { slug: string } }): Promise<Metadata> {
  const svc = await serverFetch<Service | null>(`/services/${params.slug}`, null);
  return { title: svc?.name ?? "Service", description: svc?.short_description };
}

export default async function ServiceDetail({ params }: { params: { slug: string } }) {
  const svc = await serverFetch<Service | null>(`/services/${params.slug}`, null);
  if (!svc) notFound();

  return (
    <div className="container-page py-16">
      <div className="grid gap-10 lg:grid-cols-[1fr_20rem]">
        <div>
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-brand-800 text-white">
              <ServiceIcon name={svc.icon} className="h-8 w-8" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-widest text-soft-600">{svc.category}</p>
              <h1 className="text-3xl font-semibold tracking-tight text-brand-900 dark:text-white">{svc.name}</h1>
            </div>
          </div>

          <div className="prose prose-slate mt-8 max-w-none dark:prose-invert">
            {svc.description.split("\n\n").map((p, i) => (
              <p key={i} className="text-slate-600 dark:text-slate-300">
                {p}
              </p>
            ))}
          </div>

          {svc.symptoms?.length > 0 && (
            <div className="mt-8">
              <h2 className="text-lg font-semibold text-brand-900 dark:text-white">Signs we can help with</h2>
              <ul className="mt-4 grid gap-2 sm:grid-cols-2">
                {svc.symptoms.map((s) => (
                  <li key={s} className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
                    <Check className="h-4 w-4 text-soft-500" /> {s}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {svc.approaches?.length > 0 && (
            <div className="mt-8">
              <h2 className="text-lg font-semibold text-brand-900 dark:text-white">Our approaches</h2>
              <div className="mt-4 flex flex-wrap gap-2">
                {svc.approaches.map((a) => (
                  <span key={a} className="badge bg-brand-50 text-brand-700 dark:bg-white/5 dark:text-brand-200">
                    {a}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div className="mt-8">
            <DisclaimerBanner text={ASSESSMENT_DISCLAIMER} />
          </div>
        </div>

        <aside className="h-fit lg:sticky lg:top-24">
          <div className="card">
            <p className="text-sm text-slate-500">Starting from</p>
            <p className="text-3xl font-semibold text-brand-900 dark:text-white">
              {currency(svc.base_price)}
              <span className="text-sm font-normal text-slate-500"> / session</span>
            </p>
            <Link href={`/book?service=${svc.slug}`} className="btn-accent mt-5 w-full">
              Book this service
            </Link>
            <Link href="/specialists" className="btn-outline mt-3 w-full">
              Meet our specialists
            </Link>
            <p className="mt-4 text-xs text-slate-500">
              Insurance and flexible payment options available at checkout.
            </p>
          </div>
        </aside>
      </div>
    </div>
  );
}

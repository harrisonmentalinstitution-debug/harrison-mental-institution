import type { Metadata } from "next";
import Link from "next/link";

import { SectionHeading } from "@/components/marketing/section-heading";
import { ServiceIcon } from "@/components/ui/icon";
import { serverFetch } from "@/lib/server";
import type { Service } from "@/lib/types";

export const metadata: Metadata = {
  title: "Services",
  description: "Explore our full range of mental health services and specialist care.",
};

export default async function ServicesPage() {
  const services = await serverFetch<Service[]>("/services", []);
  const categories = Array.from(new Set(services.map((s) => s.category)));

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Services"
        title="Comprehensive mental health services"
        description="Our specialists provide evidence-based, compassionate care across a wide range of needs."
      />

      {categories.map((cat) => (
        <section key={cat} className="mt-12">
          <h2 className="text-sm font-semibold uppercase tracking-widest text-soft-600">{cat}</h2>
          <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {services
              .filter((s) => s.category === cat)
              .map((s) => (
                <Link key={s.id} href={`/services/${s.slug}`} className="card transition hover:-translate-y-1 hover:shadow-glow">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-soft-100 text-soft-600 dark:bg-soft-500/15 dark:text-soft-300">
                    <ServiceIcon name={s.icon} className="h-6 w-6" />
                  </div>
                  <h3 className="mt-4 text-lg font-semibold text-brand-900 dark:text-white">{s.name}</h3>
                  <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{s.short_description}</p>
                </Link>
              ))}
          </div>
        </section>
      ))}
    </div>
  );
}

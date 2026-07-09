import { ArrowRight, HeartHandshake, Lock, Sparkles, Stethoscope } from "lucide-react";
import Link from "next/link";

import { Hero } from "@/components/marketing/hero";
import { SectionHeading } from "@/components/marketing/section-heading";
import { ServiceIcon } from "@/components/ui/icon";
import { serverFetch } from "@/lib/server";
import type { BlogPost, Service } from "@/lib/types";
import { formatDate } from "@/lib/utils";

interface Testimonial {
  id: number;
  author_name: string;
  author_role: string;
  quote: string;
  rating: number;
}

const STEPS = [
  { icon: Sparkles, title: "Take a screening", body: "Answer a short, calm questionnaire at your own pace." },
  { icon: Stethoscope, title: "A clinician reviews", body: "A licensed professional reviews your responses before any report is released." },
  { icon: HeartHandshake, title: "Get personalized support", body: "Receive your report and, if helpful, book with the right specialist." },
];

export default async function HomePage() {
  const [services, testimonials, posts] = await Promise.all([
    serverFetch<Service[]>("/services", []),
    serverFetch<Testimonial[]>("/testimonials", []),
    serverFetch<BlogPost[]>("/blog?limit=3", []),
  ]);

  return (
    <>
      <Hero />

      {/* Trust bar */}
      <section className="border-y border-cloud-200 bg-white py-8 dark:border-slate-800 dark:bg-slate-950">
        <div className="container-page grid grid-cols-2 gap-6 text-center sm:grid-cols-4">
          {[
            { icon: Lock, label: "Encrypted & confidential" },
            { icon: Stethoscope, label: "Licensed professionals" },
            { icon: HeartHandshake, label: "Human-reviewed results" },
            { icon: Sparkles, label: "Accessible & inclusive" },
          ].map((t) => (
            <div key={t.label} className="flex flex-col items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
              <t.icon className="h-6 w-6 text-soft-500" />
              {t.label}
            </div>
          ))}
        </div>
      </section>

      {/* Services */}
      <section className="container-page py-20">
        <SectionHeading
          center
          eyebrow="Our Services"
          title="Specialist care for every stage of your journey"
          description="From anxiety and depression to trauma, relationships and workplace wellness — our multidisciplinary team is here for you."
        />
        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {services.slice(0, 9).map((s) => (
            <Link
              key={s.id}
              href={`/services/${s.slug}`}
              className="card group transition hover:-translate-y-1 hover:shadow-glow"
            >
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-soft-100 text-soft-600 dark:bg-soft-500/15 dark:text-soft-300">
                <ServiceIcon name={s.icon} className="h-6 w-6" />
              </div>
              <h3 className="mt-4 text-lg font-semibold text-brand-900 dark:text-white">{s.name}</h3>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{s.short_description}</p>
              <span className="mt-4 inline-flex items-center gap-1 text-sm font-medium text-soft-600 group-hover:gap-2">
                Learn more <ArrowRight className="h-4 w-4 transition-all" />
              </span>
            </Link>
          ))}
        </div>
        <div className="mt-10 text-center">
          <Link href="/services" className="btn-outline">
            View all services
          </Link>
        </div>
      </section>

      {/* How it works */}
      <section className="bg-white py-20 dark:bg-slate-950">
        <div className="container-page">
          <SectionHeading center eyebrow="How it works" title="Support in three simple steps" />
          <div className="mt-12 grid gap-6 md:grid-cols-3">
            {STEPS.map((step, i) => (
              <div key={step.title} className="card text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-800 text-white">
                  <step.icon className="h-7 w-7" />
                </div>
                <p className="mt-4 text-xs font-semibold uppercase tracking-widest text-soft-600">
                  Step {i + 1}
                </p>
                <h3 className="mt-1 text-lg font-semibold text-brand-900 dark:text-white">
                  {step.title}
                </h3>
                <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{step.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials */}
      {testimonials.length > 0 && (
        <section className="container-page py-20">
          <SectionHeading center eyebrow="Stories" title="Trusted by people and professionals" />
          <div className="mt-12 grid gap-5 md:grid-cols-2 lg:grid-cols-4">
            {testimonials.slice(0, 4).map((t) => (
              <figure key={t.id} className="card">
                <div className="flex gap-0.5 text-amber-400">
                  {Array.from({ length: t.rating }).map((_, i) => (
                    <span key={i}>★</span>
                  ))}
                </div>
                <blockquote className="mt-3 text-sm text-slate-600 dark:text-slate-300">
                  “{t.quote}”
                </blockquote>
                <figcaption className="mt-4 text-sm font-semibold text-brand-900 dark:text-white">
                  {t.author_name}
                  <span className="block text-xs font-normal text-slate-500">{t.author_role}</span>
                </figcaption>
              </figure>
            ))}
          </div>
        </section>
      )}

      {/* Blog preview */}
      {posts.length > 0 && (
        <section className="bg-white py-20 dark:bg-slate-950">
          <div className="container-page">
            <div className="flex items-end justify-between">
              <SectionHeading eyebrow="From the blog" title="Insights for your wellbeing" />
              <Link href="/blog" className="btn-ghost hidden sm:inline-flex">
                All articles <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
            <div className="mt-10 grid gap-5 md:grid-cols-3">
              {posts.map((p) => (
                <Link key={p.id} href={`/blog/${p.slug}`} className="card transition hover:shadow-glow">
                  <p className="text-xs font-medium uppercase tracking-widest text-soft-600">
                    {p.reading_minutes} min read
                  </p>
                  <h3 className="mt-2 text-lg font-semibold text-brand-900 dark:text-white">
                    {p.title}
                  </h3>
                  <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{p.excerpt}</p>
                  {p.published_at && (
                    <p className="mt-4 text-xs text-slate-400">{formatDate(p.published_at)}</p>
                  )}
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* CTA */}
      <section className="container-page py-20">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-brand-800 to-soft-600 p-10 text-center text-white sm:p-16">
          <h2 className="text-3xl font-semibold sm:text-4xl">Take the first step today</h2>
          <p className="mx-auto mt-4 max-w-xl text-white/85">
            Whether you need a screening, a conversation, or ongoing care — we are here to help you
            feel more like yourself again.
          </p>
          <div className="mt-8 flex flex-wrap justify-center gap-3">
            <Link href="/register" className="btn bg-white px-6 py-3 text-brand-800 hover:bg-cloud-100">
              Create an account
            </Link>
            <Link href="/book" className="btn border border-white/60 px-6 py-3 text-white hover:bg-white/10">
              Book an appointment
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}

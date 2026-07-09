import type { Metadata } from "next";

import { SectionHeading } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";

export const metadata: Metadata = { title: "FAQ" };

interface FAQItem {
  id: number;
  question: string;
  answer: string;
  category: string;
}

export default async function FAQPage() {
  const faqs = await serverFetch<FAQItem[]>("/faqs", []);
  const categories = Array.from(new Set(faqs.map((f) => f.category)));

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Help Center"
        title="Frequently asked questions"
        description="Answers to common questions about our services, assessments, privacy and billing."
      />
      <div className="mt-12 space-y-10">
        {categories.map((cat) => (
          <div key={cat}>
            <h2 className="text-sm font-semibold uppercase tracking-widest text-soft-600">{cat}</h2>
            <div className="mt-4 space-y-3">
              {faqs
                .filter((f) => f.category === cat)
                .map((f) => (
                  <details key={f.id} className="card group cursor-pointer">
                    <summary className="flex list-none items-center justify-between font-medium text-brand-900 dark:text-white">
                      {f.question}
                      <span className="text-soft-500 transition group-open:rotate-45">+</span>
                    </summary>
                    <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">{f.answer}</p>
                  </details>
                ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

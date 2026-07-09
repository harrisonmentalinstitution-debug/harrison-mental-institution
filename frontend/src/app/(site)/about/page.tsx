import { HeartHandshake, ShieldCheck, Sparkles, Users } from "lucide-react";
import type { Metadata } from "next";

import { SectionHeading } from "@/components/marketing/section-heading";

export const metadata: Metadata = { title: "About Us" };

const VALUES = [
  { icon: HeartHandshake, title: "Compassion first", body: "We meet every person with empathy, dignity and zero judgment." },
  { icon: ShieldCheck, title: "Safety & privacy", body: "Healthcare-grade security and confidentiality underpin everything we do." },
  { icon: Sparkles, title: "Evidence-based", body: "Our care is grounded in proven, modern clinical approaches." },
  { icon: Users, title: "Accessible to all", body: "Inclusive, accessible design so care reaches everyone who needs it." },
];

export default function AboutPage() {
  return (
    <div className="container-page py-16">
      <SectionHeading
        center
        eyebrow="About Harrison"
        title="Reimagining mental health care"
        description="Harrison Mental Institution blends clinical excellence with warm, human-centered technology to make quality mental health care accessible, private and effective."
      />

      <div className="mx-auto mt-12 max-w-3xl space-y-6 text-slate-600 dark:text-slate-300">
        <p>
          We began with a simple belief: seeking support for your mental health should feel as
          natural and safe as caring for your physical health. That belief shapes every part of our
          platform — from the calm design of our assessments to the clinicians who review each one.
        </p>
        <p>
          Our multidisciplinary team of therapists, psychiatrists and psychologists works together
          to provide coordinated, personalized care. Whether you&apos;re taking your first screening
          or continuing a long journey, we&apos;re here for every step.
        </p>
        <p>
          Importantly, our screening tools are educational and never diagnostic. A licensed
          professional reviews your responses before your report is released — because your wellbeing
          deserves a human touch, not just an algorithm.
        </p>
      </div>

      <div className="mt-16 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {VALUES.map((v) => (
          <div key={v.title} className="card text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-soft-100 text-soft-600 dark:bg-soft-500/15 dark:text-soft-300">
              <v.icon className="h-6 w-6" />
            </div>
            <h3 className="mt-4 font-semibold text-brand-900 dark:text-white">{v.title}</h3>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{v.body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

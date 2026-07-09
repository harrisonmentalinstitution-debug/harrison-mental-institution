import { Home, Laptop, MapPin, Video } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

import { SectionHeading } from "@/components/marketing/section-heading";

export const metadata: Metadata = { title: "Online Therapy" };

const MODES = [
  { icon: Video, title: "Online video sessions", body: "Secure, encrypted video therapy from the comfort of home." },
  { icon: MapPin, title: "In-person visits", body: "Meet your specialist face-to-face at our clinics." },
  { icon: Home, title: "Home visits", body: "Care that comes to you, where available." },
];

export default function OnlineTherapyPage() {
  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Online Therapy"
        title="Therapy that fits your life"
        description="Connect with licensed professionals through secure video, in person, or at home. Your care, your way."
      />

      <div className="mt-12 grid gap-6 md:grid-cols-3">
        {MODES.map((m) => (
          <div key={m.title} className="card">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand-800 text-white">
              <m.icon className="h-6 w-6" />
            </div>
            <h3 className="mt-4 text-lg font-semibold text-brand-900 dark:text-white">{m.title}</h3>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{m.body}</p>
          </div>
        ))}
      </div>

      <div className="mt-14 flex flex-col items-center gap-6 rounded-3xl bg-gradient-to-br from-brand-800 to-soft-600 p-10 text-center text-white">
        <Laptop className="h-10 w-10" />
        <h2 className="text-2xl font-semibold">Ready to start online therapy?</h2>
        <p className="max-w-lg text-white/85">
          Book a secure video session with a specialist matched to your needs. Encrypted, private and
          convenient.
        </p>
        <Link href="/book" className="btn bg-white px-6 py-3 text-brand-800 hover:bg-cloud-100">
          Book a session
        </Link>
      </div>
    </div>
  );
}

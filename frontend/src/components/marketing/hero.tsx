"use client";
import { motion } from "framer-motion";
import { CalendarCheck, ClipboardCheck, ShieldCheck } from "lucide-react";
import Link from "next/link";

export function Hero() {
  return (
    <section className="relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute -left-24 top-0 h-96 w-96 rounded-full bg-brand-200/40 blur-3xl dark:bg-brand-500/10" />
        <div className="absolute -right-24 top-40 h-96 w-96 rounded-full bg-soft-200/40 blur-3xl dark:bg-soft-500/10" />
      </div>
      <div className="container-page grid items-center gap-12 py-16 lg:grid-cols-2 lg:py-24">
        <div>
          <motion.span
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="badge bg-white/70 text-brand-700 shadow-soft backdrop-blur dark:bg-white/5 dark:text-brand-200"
          >
            <ShieldCheck className="h-3.5 w-3.5" /> Confidential · Evidence-based · Human-reviewed
          </motion.span>
          <motion.h1
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 }}
            className="mt-5 text-4xl font-semibold leading-tight tracking-tight text-brand-900 dark:text-white sm:text-5xl lg:text-6xl"
          >
            Mental health care that feels{" "}
            <span className="bg-gradient-to-r from-brand-700 to-soft-500 bg-clip-text text-transparent">
              calm and human
            </span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="mt-5 max-w-xl text-lg text-slate-600 dark:text-slate-300"
          >
            Screening, therapy, psychiatry and support — delivered by licensed professionals. Every
            assessment is reviewed by a real clinician before you receive your report.
          </motion.p>
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15 }}
            className="mt-8 flex flex-wrap gap-3"
          >
            <Link href="/book" className="btn-accent px-6 py-3 text-base">
              <CalendarCheck className="h-5 w-5" /> Book an appointment
            </Link>
            <Link href="/assessments" className="btn-outline px-6 py-3 text-base">
              <ClipboardCheck className="h-5 w-5" /> Take a free screening
            </Link>
          </motion.div>
          <p className="mt-4 text-xs text-slate-500 dark:text-slate-400">
            Screenings are educational tools and are not a medical diagnosis.
          </p>
        </div>

        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.1 }}
          className="relative"
        >
          <div className="glass rounded-3xl p-6 shadow-soft">
            <div className="grid grid-cols-2 gap-4">
              {[
                { k: "12", v: "Screening tools" },
                { k: "21", v: "Specialist services" },
                { k: "100%", v: "Clinician-reviewed" },
                { k: "24/7", v: "Support & resources" },
              ].map((s) => (
                <div key={s.v} className="rounded-2xl bg-white/70 p-5 dark:bg-white/5">
                  <p className="text-3xl font-semibold text-brand-800 dark:text-white">{s.k}</p>
                  <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{s.v}</p>
                </div>
              ))}
            </div>
            <div className="mt-4 rounded-2xl bg-gradient-to-br from-brand-800 to-soft-600 p-5 text-white">
              <p className="text-sm font-medium">Your privacy is protected</p>
              <p className="mt-1 text-xs text-white/80">
                Encrypted messaging, role-based access, and healthcare-grade security throughout.
              </p>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}

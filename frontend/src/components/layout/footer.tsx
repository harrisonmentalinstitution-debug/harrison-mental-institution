import Link from "next/link";

import { Logo } from "@/components/ui/logo";

const COLS = [
  {
    title: "Care",
    links: [
      { href: "/services", label: "Services" },
      { href: "/assessments", label: "Assessments" },
      { href: "/online-therapy", label: "Online Therapy" },
      { href: "/book", label: "Book Appointment" },
      { href: "/specialists", label: "Meet Our Specialists" },
    ],
  },
  {
    title: "Learn",
    links: [
      { href: "/blog", label: "Blog" },
      { href: "/resources", label: "Resources" },
      { href: "/faq", label: "FAQ" },
      { href: "/emergency", label: "Emergency Help" },
    ],
  },
  {
    title: "Company",
    links: [
      { href: "/about", label: "About Us" },
      { href: "/careers", label: "Careers" },
      { href: "/contact", label: "Contact" },
      { href: "/privacy", label: "Privacy Policy" },
      { href: "/terms", label: "Terms of Service" },
    ],
  },
];

export function Footer() {
  return (
    <footer className="border-t border-cloud-200 bg-white dark:border-slate-800 dark:bg-slate-950">
      <div className="container-page grid gap-10 py-14 md:grid-cols-2 lg:grid-cols-5">
        <div className="lg:col-span-2">
          <Logo />
          <p className="mt-4 max-w-sm text-sm text-slate-500 dark:text-slate-400">
            Compassionate, evidence-based mental health care for individuals, families and
            organizations. We are here whenever you need us.
          </p>
          <p className="mt-4 rounded-xl bg-cloud-100 p-3 text-xs text-slate-500 dark:bg-slate-900 dark:text-slate-400">
            Our screening tools are educational and are not a medical diagnosis. If you are in
            crisis, call your local emergency number or visit our{" "}
            <Link href="/emergency" className="font-semibold text-soft-600">
              Emergency Help
            </Link>{" "}
            page.
          </p>
        </div>
        {COLS.map((col) => (
          <div key={col.title}>
            <h3 className="text-sm font-semibold text-brand-800 dark:text-white">{col.title}</h3>
            <ul className="mt-4 space-y-2.5">
              {col.links.map((l) => (
                <li key={l.href}>
                  <Link
                    href={l.href}
                    className="text-sm text-slate-500 transition hover:text-soft-600 dark:text-slate-400"
                  >
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      <div className="border-t border-cloud-200 py-6 dark:border-slate-800">
        <div className="container-page flex flex-col items-center justify-between gap-3 text-xs text-slate-500 sm:flex-row">
          <p>© {new Date().getFullYear()} Harrison Mental Institution. All rights reserved.</p>
          <p>HIPAA &amp; GDPR-aware · Encrypted messaging · Confidential care</p>
        </div>
      </div>
    </footer>
  );
}

import type { Metadata } from "next";

export const metadata: Metadata = { title: "Terms of Service" };

const SECTIONS = [
  ["Acceptance of terms", "By using Harrison Mental Institution, you agree to these terms. If you do not agree, please do not use the platform."],
  ["Not an emergency service", "The platform is not for emergencies. If you are in crisis or immediate danger, call your local emergency number or visit our Emergency Help page."],
  ["Nature of assessments", "All assessments are educational screening tools and are not a medical diagnosis. They do not replace professional evaluation. A licensed professional reviews submissions before any report is released."],
  ["Accounts", "You are responsible for maintaining the confidentiality of your account and for all activity under it. Provide accurate information and keep it up to date."],
  ["Acceptable use", "Do not misuse the platform, attempt to breach security, impersonate others, or use it for unlawful purposes. Clinicians must hold valid licenses."],
  ["Payments & refunds", "Fees are shown before checkout. Refunds are handled per our refund policy and applicable law. Insurance claims are subject to verification."],
  ["Limitation of liability", "To the extent permitted by law, Harrison Mental Institution is not liable for indirect or consequential damages arising from use of the platform."],
  ["Changes", "We may update these terms; continued use constitutes acceptance of the updated terms."],
  ["Contact", "Questions about these terms? Contact legal@harrison.health."],
];

export default function TermsPage() {
  return (
    <div className="container-page py-16">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-4xl font-semibold tracking-tight text-brand-900 dark:text-white">
          Terms of Service
        </h1>
        <p className="mt-3 text-sm text-slate-500">Last updated: {new Date().getFullYear()}</p>
        <div className="mt-10 space-y-8">
          {SECTIONS.map(([title, body]) => (
            <section key={title}>
              <h2 className="text-lg font-semibold text-brand-900 dark:text-white">{title}</h2>
              <p className="mt-2 text-slate-600 dark:text-slate-300">{body}</p>
            </section>
          ))}
        </div>
      </div>
    </div>
  );
}

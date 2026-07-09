import type { Metadata } from "next";

export const metadata: Metadata = { title: "Privacy Policy" };

const SECTIONS = [
  ["Our commitment", "Harrison Mental Institution is committed to protecting your privacy and the confidentiality of your health information. This policy explains what we collect, how we use it, and your rights."],
  ["Information we collect", "Account details (name, email, phone), health-related information you provide (such as assessment responses), appointment and payment records, and technical data (device, IP, usage) needed to operate the platform securely."],
  ["How we use information", "To provide and improve care, schedule appointments, process assessments and their clinical review, communicate with you, process payments, ensure security, and meet legal obligations. We never sell your personal data."],
  ["Assessments", "Assessment responses are used to generate screening indicators that are reviewed by a licensed professional before any report is released to you. Screening tools are educational and are not a medical diagnosis."],
  ["Data security", "We apply healthcare-grade safeguards: encryption in transit, encrypted messaging, role-based access control, audit logging, session and device management, and strict data-retention practices."],
  ["Your rights", "Depending on your region (including GDPR and applicable regulations), you may access, correct, export or delete your personal data, withdraw consent, and object to certain processing. Contact us to exercise these rights."],
  ["Data retention", "We retain records only as long as necessary for care continuity, legal and regulatory requirements, after which data is securely deleted or anonymized."],
  ["Contact", "For privacy questions or requests, contact privacy@harrison.health."],
];

export default function PrivacyPage() {
  return (
    <div className="container-page py-16">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-4xl font-semibold tracking-tight text-brand-900 dark:text-white">
          Privacy Policy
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

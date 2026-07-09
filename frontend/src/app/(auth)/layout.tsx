import Link from "next/link";

import { Logo } from "@/components/ui/logo";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="flex flex-col justify-center px-6 py-12 sm:px-12">
        <div className="mx-auto w-full max-w-md">
          <Logo />
          <div className="mt-10">{children}</div>
          <p className="mt-10 text-center text-xs text-slate-400">
            <Link href="/" className="hover:text-soft-600">
              ← Back to home
            </Link>
          </p>
        </div>
      </div>
      <div className="relative hidden overflow-hidden bg-gradient-to-br from-brand-800 to-soft-600 lg:block">
        <div className="absolute inset-0 flex flex-col justify-center px-16 text-white">
          <h2 className="text-3xl font-semibold leading-snug">
            Care that meets you where you are.
          </h2>
          <p className="mt-4 max-w-md text-white/85">
            Screening, therapy and support — private, secure and reviewed by licensed professionals.
          </p>
          <ul className="mt-8 space-y-3 text-sm text-white/90">
            <li>✓ Human-reviewed assessments</li>
            <li>✓ Encrypted, confidential messaging</li>
            <li>✓ Online, in-person and home visits</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

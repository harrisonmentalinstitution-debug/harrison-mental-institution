import Link from "next/link";

import { Logo } from "@/components/ui/logo";

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center px-4 text-center">
      <Logo showText={false} />
      <h1 className="mt-6 text-6xl font-semibold text-brand-800 dark:text-white">404</h1>
      <p className="mt-2 text-lg text-slate-600 dark:text-slate-300">
        We couldn&apos;t find the page you&apos;re looking for.
      </p>
      <Link href="/" className="btn-accent mt-8">
        Back to home
      </Link>
    </div>
  );
}

"use client";
import { CheckCircle2, Loader2, XCircle } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import { api } from "@/lib/api";

export default function VerifyEmailPage() {
  return (
    <Suspense fallback={null}>
      <VerifyEmail />
    </Suspense>
  );
}

function VerifyEmail() {
  const params = useSearchParams();
  const token = params.get("token") ?? "";
  const [state, setState] = useState<"loading" | "ok" | "error">("loading");

  useEffect(() => {
    if (!token) {
      setState("error");
      return;
    }
    api
      .post("/auth/verify-email", { token })
      .then(() => setState("ok"))
      .catch(() => setState("error"));
  }, [token]);

  return (
    <div className="text-center">
      {state === "loading" && (
        <>
          <Loader2 className="mx-auto h-10 w-10 animate-spin text-soft-500" />
          <p className="mt-4 text-slate-500">Verifying your email…</p>
        </>
      )}
      {state === "ok" && (
        <>
          <CheckCircle2 className="mx-auto h-12 w-12 text-soft-500" />
          <h1 className="mt-4 text-2xl font-semibold text-brand-900 dark:text-white">
            Email verified!
          </h1>
          <p className="mt-2 text-slate-500">Your account is now fully activated.</p>
          <Link href="/dashboard" className="btn-accent mt-6">
            Go to dashboard
          </Link>
        </>
      )}
      {state === "error" && (
        <>
          <XCircle className="mx-auto h-12 w-12 text-rose-500" />
          <h1 className="mt-4 text-2xl font-semibold text-brand-900 dark:text-white">
            Verification failed
          </h1>
          <p className="mt-2 text-slate-500">This link may be invalid or expired.</p>
          <Link href="/login" className="btn-outline mt-6">
            Back to sign in
          </Link>
        </>
      )}
    </div>
  );
}

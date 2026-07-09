"use client";
import Link from "next/link";
import { useState } from "react";
import { toast } from "sonner";

import { api, apiError } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post("/auth/forgot-password", { email });
      setSent(true);
    } catch (err) {
      toast.error(apiError(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-semibold text-brand-900 dark:text-white">Reset your password</h1>
      {sent ? (
        <p className="mt-4 rounded-xl bg-soft-50 p-4 text-sm text-soft-800 dark:bg-soft-500/10 dark:text-soft-200">
          If an account exists for {email}, we&apos;ve sent a password reset link. Please check your
          inbox.
        </p>
      ) : (
        <>
          <p className="mt-2 text-sm text-slate-500">
            Enter your email and we&apos;ll send you a reset link.
          </p>
          <form onSubmit={submit} className="mt-8 space-y-4">
            <div>
              <label className="label">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input"
              />
            </div>
            <button type="submit" disabled={loading} className="btn-accent w-full">
              {loading ? "Sending…" : "Send reset link"}
            </button>
          </form>
        </>
      )}
      <p className="mt-8 text-center text-sm text-slate-500">
        <Link href="/login" className="font-semibold text-soft-600">
          Back to sign in
        </Link>
      </p>
    </div>
  );
}

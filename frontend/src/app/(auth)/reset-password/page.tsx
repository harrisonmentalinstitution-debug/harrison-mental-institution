"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { toast } from "sonner";

import { api, apiError } from "@/lib/api";

export default function ResetPasswordPage() {
  return (
    <Suspense fallback={null}>
      <ResetPasswordForm />
    </Suspense>
  );
}

function ResetPasswordForm() {
  const params = useSearchParams();
  const router = useRouter();
  const token = params.get("token") ?? "";
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post("/auth/reset-password", { token, new_password: password });
      toast.success("Password reset. Please sign in.");
      router.push("/login");
    } catch (err) {
      toast.error(apiError(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-semibold text-brand-900 dark:text-white">Set a new password</h1>
      {!token ? (
        <p className="mt-4 text-sm text-rose-600">This reset link is invalid or missing a token.</p>
      ) : (
        <form onSubmit={submit} className="mt-8 space-y-4">
          <div>
            <label className="label">New password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input"
              autoComplete="new-password"
            />
          </div>
          <button type="submit" disabled={loading} className="btn-accent w-full">
            {loading ? "Updating…" : "Reset password"}
          </button>
        </form>
      )}
      <p className="mt-8 text-center text-sm text-slate-500">
        <Link href="/login" className="font-semibold text-soft-600">
          Back to sign in
        </Link>
      </p>
    </div>
  );
}

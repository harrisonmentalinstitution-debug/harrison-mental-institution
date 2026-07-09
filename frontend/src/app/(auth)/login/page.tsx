"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { toast } from "sonner";

import { API_V1 } from "@/lib/api";
import { primaryDashboard, useAuth } from "@/lib/auth";

export default function LoginPage() {
  return (
    <Suspense fallback={null}>
      <LoginForm />
    </Suspense>
  );
}

function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const login = useAuth((s) => s.login);
  const [needs2fa, setNeeds2fa] = useState(false);
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({ email: "", password: "", totp: "" });

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const user = await login(form.email, form.password, form.totp || undefined);
      toast.success(`Welcome back, ${user.first_name}!`);
      router.push(params.get("next") || primaryDashboard(user));
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Login failed";
      if (msg.toLowerCase().includes("two-factor")) {
        setNeeds2fa(true);
        toast.info("Enter your authentication code to continue.");
      } else {
        toast.error(msg);
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-semibold text-brand-900 dark:text-white">Welcome back</h1>
      <p className="mt-2 text-sm text-slate-500">Sign in to access your dashboard.</p>

      <form onSubmit={submit} className="mt-8 space-y-4">
        <div>
          <label className="label">Email</label>
          <input
            type="email"
            required
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            className="input"
            autoComplete="email"
          />
        </div>
        <div>
          <label className="label">Password</label>
          <input
            type="password"
            required
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="input"
            autoComplete="current-password"
          />
        </div>
        {needs2fa && (
          <div>
            <label className="label">Authentication code</label>
            <input
              value={form.totp}
              onChange={(e) => setForm({ ...form, totp: e.target.value })}
              className="input"
              placeholder="123456"
              inputMode="numeric"
            />
          </div>
        )}
        <div className="flex justify-end">
          <Link href="/forgot-password" className="text-sm font-medium text-soft-600">
            Forgot password?
          </Link>
        </div>
        <button type="submit" disabled={loading} className="btn-accent w-full">
          {loading ? "Signing in…" : "Sign in"}
        </button>
      </form>

      <div className="my-6 flex items-center gap-3 text-xs text-slate-400">
        <span className="h-px flex-1 bg-cloud-200 dark:bg-slate-800" /> or continue with{" "}
        <span className="h-px flex-1 bg-cloud-200 dark:bg-slate-800" />
      </div>
      <div className="grid grid-cols-2 gap-3">
        <a href={`${API_V1}/auth/google/authorize`} className="btn-outline">
          Google
        </a>
        <a href={`${API_V1}/auth/microsoft/authorize`} className="btn-outline">
          Microsoft
        </a>
      </div>

      <p className="mt-8 text-center text-sm text-slate-500">
        Don&apos;t have an account?{" "}
        <Link href="/register" className="font-semibold text-soft-600">
          Create one
        </Link>
      </p>
    </div>
  );
}

"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

import { useAuth } from "@/lib/auth";

export default function RegisterPage() {
  const router = useRouter();
  const register = useAuth((s) => s.register);
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    password: "",
    marketing_opt_in: false,
  });

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      await register(form);
      toast.success("Account created! Please check your email to verify your address.");
      router.push("/dashboard");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Registration failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-semibold text-brand-900 dark:text-white">Create your account</h1>
      <p className="mt-2 text-sm text-slate-500">Start your journey to better wellbeing.</p>

      <form onSubmit={submit} className="mt-8 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label">First name</label>
            <input
              required
              value={form.first_name}
              onChange={(e) => setForm({ ...form, first_name: e.target.value })}
              className="input"
            />
          </div>
          <div>
            <label className="label">Last name</label>
            <input
              required
              value={form.last_name}
              onChange={(e) => setForm({ ...form, last_name: e.target.value })}
              className="input"
            />
          </div>
        </div>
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
            autoComplete="new-password"
          />
          <p className="mt-1 text-xs text-slate-400">
            At least 10 characters, with upper &amp; lowercase, a number and a symbol.
          </p>
        </div>
        <label className="flex items-start gap-2 text-sm text-slate-600 dark:text-slate-300">
          <input
            type="checkbox"
            checked={form.marketing_opt_in}
            onChange={(e) => setForm({ ...form, marketing_opt_in: e.target.checked })}
            className="mt-1"
          />
          Keep me informed about wellbeing tips and updates (optional).
        </label>
        <p className="text-xs text-slate-400">
          By creating an account you agree to our{" "}
          <Link href="/terms" className="text-soft-600">
            Terms
          </Link>{" "}
          and{" "}
          <Link href="/privacy" className="text-soft-600">
            Privacy Policy
          </Link>
          .
        </p>
        <button type="submit" disabled={loading} className="btn-accent w-full">
          {loading ? "Creating account…" : "Create account"}
        </button>
      </form>

      <p className="mt-8 text-center text-sm text-slate-500">
        Already have an account?{" "}
        <Link href="/login" className="font-semibold text-soft-600">
          Sign in
        </Link>
      </p>
    </div>
  );
}

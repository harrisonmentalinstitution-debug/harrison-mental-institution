"use client";
import { useState } from "react";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import { useAuth } from "@/lib/auth";

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [form, setForm] = useState({
    first_name: user?.first_name ?? "",
    last_name: user?.last_name ?? "",
    phone: user?.phone ?? "",
    bio: user?.bio ?? "",
  });
  const [pwd, setPwd] = useState({ current: "", next: "" });

  // 2FA setup state
  const [twoFa, setTwoFa] = useState<{ secret: string; qr_svg: string } | null>(null);
  const [code, setCode] = useState("");
  const [backupCodes, setBackupCodes] = useState<string[]>([]);

  async function saveProfile(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api.patch("/me", form);
      await refreshUser();
      toast.success("Profile updated.");
    } catch (err) {
      toast.error(apiError(err));
    }
  }

  async function changePassword(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api.post("/auth/change-password", { current_password: pwd.current, new_password: pwd.next });
      setPwd({ current: "", next: "" });
      toast.success("Password changed.");
    } catch (err) {
      toast.error(apiError(err));
    }
  }

  async function begin2fa() {
    try {
      const { data } = await api.post("/auth/2fa/setup");
      setTwoFa({ secret: data.secret, qr_svg: data.qr_svg });
    } catch (err) {
      toast.error(apiError(err));
    }
  }

  async function confirm2fa() {
    if (!twoFa) return;
    try {
      const { data } = await api.post(`/auth/2fa/confirm?secret=${encodeURIComponent(twoFa.secret)}`, { code });
      setBackupCodes(data.backup_codes);
      setTwoFa(null);
      setCode("");
      await refreshUser();
      toast.success("Two-factor authentication enabled.");
    } catch (err) {
      toast.error(apiError(err));
    }
  }

  return (
    <div className="max-w-2xl">
      <PageIntro title="Profile & security" description="Manage your personal details and account security." />

      <form onSubmit={saveProfile} className="card space-y-4">
        <h3 className="font-semibold text-brand-900 dark:text-white">Personal details</h3>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label">First name</label>
            <input value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} className="input" />
          </div>
          <div>
            <label className="label">Last name</label>
            <input value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} className="input" />
          </div>
        </div>
        <div>
          <label className="label">Phone</label>
          <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} className="input" />
        </div>
        <div>
          <label className="label">Bio</label>
          <textarea value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} rows={3} className="input" />
        </div>
        <button type="submit" className="btn-accent">Save changes</button>
      </form>

      <form onSubmit={changePassword} className="card mt-6 space-y-4">
        <h3 className="font-semibold text-brand-900 dark:text-white">Change password</h3>
        <div>
          <label className="label">Current password</label>
          <input type="password" value={pwd.current} onChange={(e) => setPwd({ ...pwd, current: e.target.value })} className="input" />
        </div>
        <div>
          <label className="label">New password</label>
          <input type="password" value={pwd.next} onChange={(e) => setPwd({ ...pwd, next: e.target.value })} className="input" />
        </div>
        <button type="submit" className="btn-outline">Update password</button>
      </form>

      <div className="card mt-6">
        <h3 className="font-semibold text-brand-900 dark:text-white">Two-factor authentication</h3>
        <p className="mt-1 text-sm text-slate-500">
          Add an extra layer of security using an authenticator app.
        </p>
        {user?.is_2fa_enabled ? (
          <p className="mt-3 rounded-lg bg-soft-50 p-3 text-sm text-soft-700 dark:bg-soft-500/10">
            ✓ Two-factor authentication is enabled on your account.
          </p>
        ) : twoFa ? (
          <div className="mt-4">
            <p className="text-sm text-slate-500">Scan this QR code with your authenticator app:</p>
            <div className="mt-3 w-40" dangerouslySetInnerHTML={{ __html: twoFa.qr_svg }} />
            <p className="mt-2 text-xs text-slate-400">Or enter secret: <code>{twoFa.secret}</code></p>
            <input
              value={code}
              onChange={(e) => setCode(e.target.value)}
              placeholder="Enter 6-digit code"
              className="input mt-3 max-w-xs"
            />
            <button onClick={confirm2fa} className="btn-accent mt-3">Enable 2FA</button>
          </div>
        ) : (
          <button onClick={begin2fa} className="btn-outline mt-3">Set up 2FA</button>
        )}

        {backupCodes.length > 0 && (
          <div className="mt-4 rounded-lg bg-amber-50 p-4 text-sm dark:bg-amber-500/10">
            <p className="font-semibold text-amber-800 dark:text-amber-200">
              Save your backup codes securely:
            </p>
            <div className="mt-2 grid grid-cols-2 gap-1 font-mono text-xs">
              {backupCodes.map((c) => (
                <span key={c}>{c}</span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

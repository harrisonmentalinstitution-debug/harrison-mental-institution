"use client";
import { useState } from "react";
import { toast } from "sonner";

import { api, apiError } from "@/lib/api";

export function CareerApplyForm({ slug, title }: { slug: string; title: string }) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    setLoading(true);
    try {
      await api.post(`/careers/${slug}/apply`, {
        full_name: form.get("full_name"),
        email: form.get("email"),
        phone: form.get("phone"),
        cover_letter: form.get("cover_letter"),
      });
      toast.success("Application submitted. Thank you!");
      setOpen(false);
    } catch (err) {
      toast.error(apiError(err));
    } finally {
      setLoading(false);
    }
  }

  if (!open) {
    return (
      <button onClick={() => setOpen(true)} className="btn-outline mt-4">
        Apply for {title}
      </button>
    );
  }

  return (
    <form onSubmit={submit} className="mt-4 grid gap-3 rounded-xl bg-cloud-50 p-4 dark:bg-slate-800/50">
      <div className="grid gap-3 sm:grid-cols-2">
        <input name="full_name" required placeholder="Full name" className="input" />
        <input name="email" type="email" required placeholder="Email" className="input" />
      </div>
      <input name="phone" placeholder="Phone (optional)" className="input" />
      <textarea name="cover_letter" rows={4} placeholder="Cover letter" className="input" />
      <div className="flex gap-2">
        <button type="submit" disabled={loading} className="btn-accent">
          {loading ? "Submitting…" : "Submit application"}
        </button>
        <button type="button" onClick={() => setOpen(false)} className="btn-ghost">
          Cancel
        </button>
      </div>
    </form>
  );
}

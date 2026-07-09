"use client";
import { Mail, MapPin, Phone } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { SectionHeading } from "@/components/marketing/section-heading";
import { api, apiError } from "@/lib/api";

export default function ContactPage() {
  const [loading, setLoading] = useState(false);

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    setLoading(true);
    try {
      await api.post("/contact", {
        name: form.get("name"),
        email: form.get("email"),
        phone: form.get("phone"),
        subject: form.get("subject"),
        message: form.get("message"),
      });
      toast.success("Thank you for reaching out. We'll respond shortly.");
      (e.target as HTMLFormElement).reset();
    } catch (err) {
      toast.error(apiError(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container-page py-16">
      <div className="grid gap-12 lg:grid-cols-2">
        <div>
          <SectionHeading
            eyebrow="Contact"
            title="We're here to help"
            description="Questions about our services, appointments or your account? Send us a message and our team will get back to you."
          />
          <div className="mt-8 space-y-4">
            <div className="flex items-center gap-3 text-slate-600 dark:text-slate-300">
              <Mail className="h-5 w-5 text-soft-500" /> care@harrison.health
            </div>
            <div className="flex items-center gap-3 text-slate-600 dark:text-slate-300">
              <Phone className="h-5 w-5 text-soft-500" /> +1 (555) 010-2040
            </div>
            <div className="flex items-center gap-3 text-slate-600 dark:text-slate-300">
              <MapPin className="h-5 w-5 text-soft-500" /> 100 Wellbeing Ave, Suite 200
            </div>
          </div>
        </div>

        <form onSubmit={submit} className="card space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label">Name</label>
              <input name="name" required className="input" />
            </div>
            <div>
              <label className="label">Email</label>
              <input name="email" type="email" required className="input" />
            </div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label">Phone (optional)</label>
              <input name="phone" className="input" />
            </div>
            <div>
              <label className="label">Subject</label>
              <input name="subject" className="input" />
            </div>
          </div>
          <div>
            <label className="label">Message</label>
            <textarea name="message" rows={5} required className="input" />
          </div>
          <button type="submit" disabled={loading} className="btn-accent w-full">
            {loading ? "Sending…" : "Send message"}
          </button>
        </form>
      </div>
    </div>
  );
}

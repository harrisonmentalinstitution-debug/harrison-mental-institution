"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import type { BlogPost, Service } from "@/lib/types";
import { cn, formatDate } from "@/lib/utils";

interface FAQItem {
  id: number;
  question: string;
  answer: string;
  category: string;
}

export default function AdminCMS() {
  const [tab, setTab] = useState<"blog" | "services" | "faqs">("blog");
  return (
    <div>
      <PageIntro title="Content management" description="Manage blog posts, services and FAQs." />
      <div className="mb-6 flex gap-2">
        {(["blog", "services", "faqs"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={cn(
              "rounded-xl px-4 py-2 text-sm font-medium capitalize transition",
              tab === t ? "bg-brand-800 text-white" : "bg-white text-slate-600 dark:bg-slate-900 dark:text-slate-300",
            )}
          >
            {t}
          </button>
        ))}
      </div>
      {tab === "blog" && <BlogManager />}
      {tab === "services" && <ServicesManager />}
      {tab === "faqs" && <FaqManager />}
    </div>
  );
}

function BlogManager() {
  const qc = useQueryClient();
  const [form, setForm] = useState({ title: "", excerpt: "", content: "", status: "draft" });
  const { data: posts = [] } = useQuery({
    queryKey: ["cms-blog"],
    queryFn: async () => (await api.get<BlogPost[]>("/cms/blog")).data,
  });
  const create = useMutation({
    mutationFn: () => api.post("/cms/blog", form),
    onSuccess: () => {
      toast.success("Post saved.");
      setForm({ title: "", excerpt: "", content: "", status: "draft" });
      qc.invalidateQueries({ queryKey: ["cms-blog"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });
  const publish = useMutation({
    mutationFn: (id: number) => api.put(`/cms/blog/${id}`, { status: "published" }),
    onSuccess: () => {
      toast.success("Published.");
      qc.invalidateQueries({ queryKey: ["cms-blog"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="card space-y-3">
        <h3 className="font-semibold text-brand-900 dark:text-white">New / draft post</h3>
        <input placeholder="Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} className="input" />
        <input placeholder="Excerpt" value={form.excerpt} onChange={(e) => setForm({ ...form, excerpt: e.target.value })} className="input" />
        <textarea placeholder="Content" rows={8} value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} className="input" />
        <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} className="input max-w-[12rem]">
          <option value="draft">Draft</option>
          <option value="published">Publish now</option>
        </select>
        <button onClick={() => create.mutate()} disabled={!form.title || create.isPending} className="btn-accent">
          <Plus className="h-4 w-4" /> Save post
        </button>
      </div>
      <div className="space-y-2">
        {posts.map((p) => (
          <div key={p.id} className="card flex items-center justify-between py-3">
            <div>
              <p className="font-medium text-brand-900 dark:text-white">{p.title}</p>
              <p className="text-xs text-slate-400">
                {p.status} · {p.published_at ? formatDate(p.published_at) : "—"}
              </p>
            </div>
            {p.status !== "published" && (
              <button onClick={() => publish.mutate(p.id)} className="btn-outline text-xs">
                Publish
              </button>
            )}
          </div>
        ))}
        {posts.length === 0 && <p className="text-sm text-slate-500">No posts yet.</p>}
      </div>
    </div>
  );
}

function ServicesManager() {
  const { data: services = [] } = useQuery({
    queryKey: ["services"],
    queryFn: async () => (await api.get<Service[]>("/services")).data,
  });
  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {services.map((s) => (
        <div key={s.id} className="card">
          <p className="font-semibold text-brand-900 dark:text-white">{s.name}</p>
          <p className="mt-1 text-xs text-slate-400 capitalize">{s.category}</p>
          <p className="mt-2 text-sm text-slate-500">{s.short_description}</p>
        </div>
      ))}
    </div>
  );
}

function FaqManager() {
  const qc = useQueryClient();
  const [form, setForm] = useState({ question: "", answer: "", category: "general" });
  const { data: faqs = [] } = useQuery({
    queryKey: ["faqs"],
    queryFn: async () => (await api.get<FAQItem[]>("/faqs")).data,
  });
  const create = useMutation({
    mutationFn: () => api.post("/cms/faqs", form),
    onSuccess: () => {
      toast.success("FAQ added.");
      setForm({ question: "", answer: "", category: "general" });
      qc.invalidateQueries({ queryKey: ["faqs"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });
  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="card space-y-3">
        <h3 className="font-semibold text-brand-900 dark:text-white">New FAQ</h3>
        <input placeholder="Question" value={form.question} onChange={(e) => setForm({ ...form, question: e.target.value })} className="input" />
        <textarea placeholder="Answer" rows={4} value={form.answer} onChange={(e) => setForm({ ...form, answer: e.target.value })} className="input" />
        <input placeholder="Category" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="input max-w-[12rem]" />
        <button onClick={() => create.mutate()} disabled={!form.question || create.isPending} className="btn-accent">
          Add FAQ
        </button>
      </div>
      <div className="space-y-2">
        {faqs.map((f) => (
          <div key={f.id} className="card py-3">
            <p className="font-medium text-brand-900 dark:text-white">{f.question}</p>
            <p className="mt-1 text-sm text-slate-500">{f.answer}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

import type { Metadata } from "next";
import Link from "next/link";

import { SectionHeading } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";
import type { BlogPost } from "@/lib/types";
import { formatDate } from "@/lib/utils";

export const metadata: Metadata = { title: "Blog" };

export default async function BlogPage() {
  const posts = await serverFetch<BlogPost[]>("/blog?limit=50", []);
  const [featured, ...rest] = posts;

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Blog"
        title="Insights, guidance & stories"
        description="Evidence-informed articles from our clinical team to support your wellbeing."
      />

      {featured && (
        <Link
          href={`/blog/${featured.slug}`}
          className="card mt-10 flex flex-col gap-4 transition hover:shadow-glow lg:flex-row lg:items-center"
        >
          <div className="flex-1">
            <span className="badge bg-soft-100 text-soft-700">Featured</span>
            <h2 className="mt-3 text-2xl font-semibold text-brand-900 dark:text-white">
              {featured.title}
            </h2>
            <p className="mt-2 text-slate-600 dark:text-slate-400">{featured.excerpt}</p>
            <p className="mt-4 text-xs text-slate-400">
              {featured.published_at && formatDate(featured.published_at)} · {featured.reading_minutes} min read
            </p>
          </div>
        </Link>
      )}

      <div className="mt-8 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
        {rest.map((p) => (
          <Link key={p.id} href={`/blog/${p.slug}`} className="card transition hover:shadow-glow">
            <p className="text-xs font-medium uppercase tracking-widest text-soft-600">
              {p.reading_minutes} min read
            </p>
            <h3 className="mt-2 text-lg font-semibold text-brand-900 dark:text-white">{p.title}</h3>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{p.excerpt}</p>
            {p.published_at && <p className="mt-4 text-xs text-slate-400">{formatDate(p.published_at)}</p>}
          </Link>
        ))}
      </div>
      {posts.length === 0 && <p className="mt-10 text-slate-500">No articles published yet.</p>}
    </div>
  );
}

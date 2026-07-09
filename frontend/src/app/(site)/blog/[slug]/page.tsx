import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";

import { serverFetch } from "@/lib/server";
import type { BlogPost } from "@/lib/types";
import { formatDate } from "@/lib/utils";

export async function generateMetadata({ params }: { params: { slug: string } }): Promise<Metadata> {
  const post = await serverFetch<BlogPost | null>(`/blog/${params.slug}`, null);
  return { title: post?.title ?? "Article", description: post?.excerpt };
}

export default async function BlogDetail({ params }: { params: { slug: string } }) {
  const post = await serverFetch<BlogPost | null>(`/blog/${params.slug}`, null);
  if (!post) notFound();

  return (
    <article className="container-page py-16">
      <div className="mx-auto max-w-3xl">
        <Link href="/blog" className="text-sm font-medium text-soft-600">
          ← Back to blog
        </Link>
        <h1 className="mt-4 text-4xl font-semibold tracking-tight text-brand-900 dark:text-white">
          {post.title}
        </h1>
        <p className="mt-3 text-sm text-slate-500">
          {post.published_at && formatDate(post.published_at)} · {post.reading_minutes} min read
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          {post.tags.map((t) => (
            <span key={t} className="badge bg-brand-50 text-brand-700 dark:bg-white/5 dark:text-brand-200">
              #{t}
            </span>
          ))}
        </div>
        <div className="prose prose-slate mt-8 max-w-none dark:prose-invert">
          {post.content.split("\n\n").map((p, i) => (
            <p key={i} className="text-slate-700 dark:text-slate-300">
              {p}
            </p>
          ))}
        </div>
      </div>
    </article>
  );
}

import { FileText, Headphones, Image as ImageIcon, PlayCircle } from "lucide-react";
import type { Metadata } from "next";

import { SectionHeading } from "@/components/marketing/section-heading";
import { serverFetch } from "@/lib/server";

export const metadata: Metadata = { title: "Resources" };

interface Resource {
  id: number;
  slug: string;
  title: string;
  summary: string;
  resource_type: string;
  tags: string[];
}

const TYPE_ICON: Record<string, typeof FileText> = {
  article: FileText,
  guide: FileText,
  video: PlayCircle,
  podcast: Headphones,
  infographic: ImageIcon,
  research: FileText,
};

export default async function ResourcesPage() {
  const resources = await serverFetch<Resource[]>("/resources", []);

  return (
    <div className="container-page py-16">
      <SectionHeading
        eyebrow="Knowledge Center"
        title="Educational resources & self-help"
        description="Articles, guides, videos and more to support your mental wellbeing. For education only — not medical advice."
      />
      <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {resources.map((r) => {
          const Icon = TYPE_ICON[r.resource_type] ?? FileText;
          return (
            <div key={r.id} className="card">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-soft-600">
                <Icon className="h-4 w-4" /> {r.resource_type}
              </div>
              <h3 className="mt-3 text-lg font-semibold text-brand-900 dark:text-white">{r.title}</h3>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{r.summary}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
}

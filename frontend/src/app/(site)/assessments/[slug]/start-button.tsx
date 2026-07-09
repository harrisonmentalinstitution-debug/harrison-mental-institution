"use client";
import { ArrowRight } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

import { api, apiError, tokenStore } from "@/lib/api";

export function StartAssessmentButton({ slug }: { slug: string }) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  async function start() {
    if (!tokenStore.access) {
      router.push(`/login?next=/assessments/${slug}`);
      return;
    }
    setLoading(true);
    try {
      const { data } = await api.post("/assessments/submissions/start", { template_slug: slug });
      router.push(`/assessment/${data.id}`);
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setLoading(false);
    }
  }

  return (
    <button onClick={start} disabled={loading} className="btn-accent px-6 py-3 text-base">
      {loading ? "Starting…" : "Start assessment"} <ArrowRight className="h-5 w-5" />
    </button>
  );
}

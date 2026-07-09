"use client";
import { useMutation } from "@tanstack/react-query";
import {
  BarChart3,
  FileText,
  Mail,
  Newspaper,
  ScrollText,
  Search,
  Sparkles,
} from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { BarChartCard } from "@/components/dashboard/charts";
import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";

const TOOLS = [
  { id: "email", label: "Email Generator", icon: Mail, placeholder: "e.g. Write an appointment reminder email for tomorrow's 10am session." },
  { id: "report", label: "Report Generator", icon: FileText, placeholder: "e.g. Draft this month's business performance report." },
  { id: "research", label: "Research Assistant", icon: Search, placeholder: "e.g. Summarize best practices for reducing appointment no-shows." },
  { id: "content", label: "Content Generator", icon: Newspaper, placeholder: "e.g. Write a blog post on managing workplace stress." },
  { id: "document", label: "Document Generator", icon: ScrollText, placeholder: "e.g. Create a referral letter template." },
  { id: "analytics", label: "Analytics Assistant", icon: BarChart3, placeholder: "e.g. Which services are growing this quarter?" },
];

const REPORT_TYPES = [
  { value: "monthly_summary", label: "Monthly Summary" },
  { value: "assessment_analytics", label: "Assessment Analytics" },
  { value: "revenue", label: "Revenue" },
  { value: "staff_productivity", label: "Staff Productivity" },
];

interface AiResult {
  output: string;
  citations: string[];
  chart: { title: string; series: { label: string; value: number }[] } | null;
}

export default function AdminAI() {
  const [tool, setTool] = useState(TOOLS[0]);
  const [prompt, setPrompt] = useState("");
  const [reportType, setReportType] = useState("monthly_summary");
  const [result, setResult] = useState<AiResult | null>(null);

  const run = useMutation({
    mutationFn: async () => {
      const { data } = await api.post<AiResult>("/ai/admin/run", {
        tool: tool.id,
        prompt,
        context: tool.id === "report" || tool.id === "analytics" ? { report_type: reportType } : {},
      });
      return data;
    },
    onSuccess: (data) => setResult(data),
    onError: (e) => toast.error(apiError(e)),
  });

  return (
    <div>
      <PageIntro
        title="Administrator AI Workspace"
        description="A productivity suite for staff. Not used for diagnosing patients."
      />

      <div className="grid gap-6 lg:grid-cols-[16rem_1fr]">
        <div className="space-y-2">
          {TOOLS.map((t) => (
            <button
              key={t.id}
              onClick={() => {
                setTool(t);
                setResult(null);
              }}
              className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                tool.id === t.id
                  ? "bg-brand-800 text-white"
                  : "bg-white text-slate-600 hover:bg-cloud-100 dark:bg-slate-900 dark:text-slate-300"
              }`}
            >
              <t.icon className="h-5 w-5" /> {t.label}
            </button>
          ))}
        </div>

        <div>
          <div className="card">
            <h3 className="flex items-center gap-2 font-semibold text-brand-900 dark:text-white">
              <tool.icon className="h-5 w-5 text-soft-500" /> {tool.label}
            </h3>
            {(tool.id === "report" || tool.id === "analytics") && (
              <div className="mt-4">
                <label className="label">Data source</label>
                <select value={reportType} onChange={(e) => setReportType(e.target.value)} className="input max-w-xs">
                  {REPORT_TYPES.map((r) => (
                    <option key={r.value} value={r.value}>
                      {r.label}
                    </option>
                  ))}
                </select>
              </div>
            )}
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              rows={4}
              placeholder={tool.placeholder}
              className="input mt-4"
            />
            <button
              onClick={() => run.mutate()}
              disabled={!prompt.trim() || run.isPending}
              className="btn-accent mt-4"
            >
              <Sparkles className="h-4 w-4" /> {run.isPending ? "Generating…" : "Generate"}
            </button>
          </div>

          {result && (
            <div className="card mt-6">
              <div className="prose prose-slate max-w-none whitespace-pre-line text-sm dark:prose-invert">
                {result.output}
              </div>
              {result.chart && (
                <div className="mt-6">
                  <h4 className="text-sm font-semibold text-brand-900 dark:text-white">{result.chart.title}</h4>
                  <BarChartCard data={result.chart.series} />
                </div>
              )}
              {result.citations.length > 0 && (
                <div className="mt-4 border-t border-cloud-200 pt-3 dark:border-slate-800">
                  <p className="text-xs font-semibold uppercase text-slate-400">Sources</p>
                  <ul className="mt-1 list-inside list-disc text-xs text-slate-500">
                    {result.citations.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                </div>
              )}
              <button
                onClick={() => navigator.clipboard.writeText(result.output).then(() => toast.success("Copied"))}
                className="btn-outline mt-4"
              >
                Copy output
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

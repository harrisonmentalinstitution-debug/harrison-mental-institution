"use client";
import { useQuery } from "@tanstack/react-query";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api } from "@/lib/api";

interface Setting {
  id: number;
  key: string;
  value: Record<string, unknown>;
  description: string;
  is_public: boolean;
}
interface AuditLog {
  id: number;
  actor_id: number | null;
  action: string;
  resource_type: string;
  created_at: string;
}

export default function AdminSettings() {
  const { data: settings = [] } = useQuery({
    queryKey: ["settings"],
    queryFn: async () => (await api.get<Setting[]>("/admin/settings")).data,
  });
  const { data: audit } = useQuery({
    queryKey: ["audit"],
    queryFn: async () => (await api.get<{ items: AuditLog[] }>("/admin/audit-logs")).data,
  });

  return (
    <div>
      <PageIntro title="Settings & audit" description="Site configuration and security audit trail." />

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Site settings</h3>
          <div className="mt-4 space-y-3">
            {settings.map((s) => (
              <div key={s.id} className="rounded-lg bg-cloud-50 p-3 dark:bg-slate-800/50">
                <p className="text-sm font-medium text-brand-900 dark:text-white">{s.key}</p>
                <pre className="mt-1 overflow-x-auto text-xs text-slate-500">{JSON.stringify(s.value, null, 2)}</pre>
              </div>
            ))}
            {settings.length === 0 && <p className="text-sm text-slate-500">No settings configured.</p>}
          </div>
        </div>

        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Audit log</h3>
          <div className="mt-4 max-h-96 space-y-2 overflow-y-auto">
            {(audit?.items ?? []).map((a) => (
              <div key={a.id} className="flex items-center justify-between rounded-lg bg-cloud-50 p-2.5 text-xs dark:bg-slate-800/50">
                <span className="font-medium text-brand-900 dark:text-white">{a.action}</span>
                <span className="text-slate-400">{new Date(a.created_at).toLocaleString()}</span>
              </div>
            ))}
            {(audit?.items ?? []).length === 0 && <p className="text-sm text-slate-500">No audit entries.</p>}
          </div>
        </div>
      </div>
    </div>
  );
}

"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import { formatDateTime } from "@/lib/utils";

interface Contact {
  id: number;
  name: string;
  email: string;
  phone: string | null;
  subject: string;
  message: string;
  status: string;
  created_at: string;
}

export default function AdminContact() {
  const qc = useQueryClient();
  const { data: requests = [] } = useQuery({
    queryKey: ["contact-requests"],
    queryFn: async () => (await api.get<Contact[]>("/admin/contact-requests")).data,
  });

  const update = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) =>
      api.patch(`/admin/contact-requests/${id}?status=${status}`),
    onSuccess: () => {
      toast.success("Updated.");
      qc.invalidateQueries({ queryKey: ["contact-requests"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  return (
    <div>
      <PageIntro title="Contact inbox" description="Messages submitted through the contact form." />
      <div className="space-y-3">
        {requests.map((c) => (
          <div key={c.id} className="card">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="font-semibold text-brand-900 dark:text-white">
                  {c.name} <span className="text-xs font-normal text-slate-400">· {c.email}</span>
                </p>
                <p className="text-xs text-slate-400">{formatDateTime(c.created_at)}</p>
              </div>
              <select
                value={c.status}
                onChange={(e) => update.mutate({ id: c.id, status: e.target.value })}
                className="input max-w-[10rem] py-1.5 text-sm"
              >
                <option value="new">New</option>
                <option value="in_progress">In progress</option>
                <option value="resolved">Resolved</option>
                <option value="spam">Spam</option>
              </select>
            </div>
            {c.subject && <p className="mt-2 text-sm font-medium text-slate-700 dark:text-slate-200">{c.subject}</p>}
            <p className="mt-1 text-sm text-slate-500">{c.message}</p>
          </div>
        ))}
        {requests.length === 0 && <p className="text-sm text-slate-500">No contact requests.</p>}
      </div>
    </div>
  );
}

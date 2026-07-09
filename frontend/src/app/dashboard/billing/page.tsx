"use client";
import { useQuery } from "@tanstack/react-query";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api } from "@/lib/api";
import { currency, formatDate } from "@/lib/utils";

interface Payment {
  id: number;
  provider: string;
  status: string;
  amount: number;
  currency: string;
  description: string;
  paid_at: string | null;
  created_at: string;
}
interface Invoice {
  id: number;
  number: string;
  total: number;
  currency: string;
  issued_at: string;
}

export default function BillingPage() {
  const { data: payments = [] } = useQuery({
    queryKey: ["payments"],
    queryFn: async () => (await api.get<Payment[]>("/payments")).data,
  });
  const { data: invoices = [] } = useQuery({
    queryKey: ["invoices"],
    queryFn: async () => (await api.get<Invoice[]>("/payments/invoices")).data,
  });

  return (
    <div>
      <PageIntro title="Billing" description="Your payments, receipts and invoices." />

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Payments</h3>
          <div className="mt-4 space-y-2">
            {payments.map((p) => (
              <div key={p.id} className="flex items-center justify-between rounded-lg bg-cloud-50 p-3 text-sm dark:bg-slate-800/50">
                <div>
                  <p className="font-medium text-brand-900 dark:text-white">{p.description}</p>
                  <p className="text-xs text-slate-400 capitalize">
                    {p.provider} · {p.paid_at ? formatDate(p.paid_at) : formatDate(p.created_at)}
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-semibold">{currency(p.amount, p.currency)}</p>
                  <span
                    className={`badge ${
                      p.status === "succeeded" ? "bg-soft-100 text-soft-700" : "bg-amber-100 text-amber-700"
                    }`}
                  >
                    {p.status}
                  </span>
                </div>
              </div>
            ))}
            {payments.length === 0 && <p className="text-sm text-slate-500">No payments yet.</p>}
          </div>
        </div>

        <div className="card">
          <h3 className="font-semibold text-brand-900 dark:text-white">Invoices</h3>
          <div className="mt-4 space-y-2">
            {invoices.map((inv) => (
              <div key={inv.id} className="flex items-center justify-between rounded-lg bg-cloud-50 p-3 text-sm dark:bg-slate-800/50">
                <div>
                  <p className="font-medium text-brand-900 dark:text-white">{inv.number}</p>
                  <p className="text-xs text-slate-400">{formatDate(inv.issued_at)}</p>
                </div>
                <p className="font-semibold">{currency(inv.total, inv.currency)}</p>
              </div>
            ))}
            {invoices.length === 0 && <p className="text-sm text-slate-500">No invoices yet.</p>}
          </div>
        </div>
      </div>
    </div>
  );
}

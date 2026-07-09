"use client";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { UserPlus } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { api, apiError } from "@/lib/api";
import type { Paginated, User } from "@/lib/types";
import { formatDate, initials } from "@/lib/utils";

const ALL_ROLES = [
  "patient",
  "therapist",
  "psychiatrist",
  "psychologist",
  "receptionist",
  "administrator",
  "super_administrator",
];

export default function AdminUsers() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ first_name: "", last_name: "", email: "", password: "", roles: ["patient"] });

  const { data } = useQuery({
    queryKey: ["admin-users", search, roleFilter],
    queryFn: async () =>
      (
        await api.get<Paginated<User>>("/admin/users", {
          params: { search: search || undefined, role: roleFilter || undefined, page_size: 50 },
        })
      ).data,
  });

  const create = useMutation({
    mutationFn: () => api.post("/admin/users", form),
    onSuccess: () => {
      toast.success("User created.");
      setShowCreate(false);
      setForm({ first_name: "", last_name: "", email: "", password: "", roles: ["patient"] });
      qc.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const toggleActive = useMutation({
    mutationFn: (u: User) => api.patch(`/admin/users/${u.id}`, { is_active: !u.is_active }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (e) => toast.error(apiError(e)),
  });

  const users = data?.items ?? [];

  return (
    <div>
      <PageIntro title="Users & staff" description="Manage accounts, roles and access." />

      <div className="mb-4 flex flex-wrap items-center gap-3">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search name or email…"
          className="input max-w-xs"
        />
        <select value={roleFilter} onChange={(e) => setRoleFilter(e.target.value)} className="input max-w-[12rem]">
          <option value="">All roles</option>
          {ALL_ROLES.map((r) => (
            <option key={r} value={r}>
              {r.replace(/_/g, " ")}
            </option>
          ))}
        </select>
        <button onClick={() => setShowCreate((v) => !v)} className="btn-accent ml-auto">
          <UserPlus className="h-4 w-4" /> New user
        </button>
      </div>

      {showCreate && (
        <div className="card mb-4 grid gap-3 sm:grid-cols-2">
          <input placeholder="First name" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} className="input" />
          <input placeholder="Last name" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} className="input" />
          <input placeholder="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="input" />
          <input placeholder="Temporary password" type="text" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} className="input" />
          <select
            value={form.roles[0]}
            onChange={(e) => setForm({ ...form, roles: [e.target.value] })}
            className="input"
          >
            {ALL_ROLES.map((r) => (
              <option key={r} value={r}>
                {r.replace(/_/g, " ")}
              </option>
            ))}
          </select>
          <button onClick={() => create.mutate()} disabled={create.isPending} className="btn-accent">
            Create user
          </button>
        </div>
      )}

      <div className="card overflow-x-auto p-0">
        <table className="w-full text-sm">
          <thead className="border-b border-cloud-200 text-left text-xs uppercase text-slate-400 dark:border-slate-800">
            <tr>
              <th className="px-4 py-3">User</th>
              <th className="px-4 py-3">Roles</th>
              <th className="px-4 py-3">Joined</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="border-b border-cloud-100 dark:border-slate-800/50">
                <td className="px-4 py-3">
                  <div className="flex items-center gap-3">
                    <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-800 text-xs font-semibold text-white">
                      {initials(u.first_name, u.last_name)}
                    </span>
                    <div>
                      <p className="font-medium text-brand-900 dark:text-white">
                        {u.first_name} {u.last_name}
                      </p>
                      <p className="text-xs text-slate-400">{u.email}</p>
                    </div>
                  </div>
                </td>
                <td className="px-4 py-3">
                  <div className="flex flex-wrap gap-1">
                    {u.roles.map((r) => (
                      <span key={r.id} className="badge bg-cloud-200 capitalize text-slate-600">
                        {r.name.replace(/_/g, " ")}
                      </span>
                    ))}
                  </div>
                </td>
                <td className="px-4 py-3 text-slate-500">{formatDate(u.created_at)}</td>
                <td className="px-4 py-3">
                  <span className={`badge ${u.is_active ? "bg-soft-100 text-soft-700" : "bg-rose-100 text-rose-700"}`}>
                    {u.is_active ? "Active" : "Inactive"}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <button onClick={() => toggleActive.mutate(u)} className="text-xs font-medium text-soft-600">
                    {u.is_active ? "Deactivate" : "Activate"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {users.length === 0 && <p className="p-6 text-center text-sm text-slate-400">No users found.</p>}
      </div>
    </div>
  );
}

"use client";
import {
  BarChart3,
  CalendarDays,
  ClipboardCheck,
  FileText,
  Inbox,
  LayoutDashboard,
  Settings,
  Sparkles,
  Users,
} from "lucide-react";

import { DashboardShell, type NavItem } from "@/components/dashboard/dashboard-shell";

const NAV: NavItem[] = [
  { href: "/admin", label: "Overview", icon: LayoutDashboard },
  { href: "/admin/assessments", label: "Review Center", icon: ClipboardCheck },
  { href: "/admin/users", label: "Users & Staff", icon: Users },
  { href: "/admin/appointments", label: "Appointments", icon: CalendarDays },
  { href: "/admin/cms", label: "CMS & Blog", icon: FileText },
  { href: "/admin/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/admin/ai", label: "AI Workspace", icon: Sparkles },
  { href: "/admin/contact", label: "Contact Inbox", icon: Inbox },
  { href: "/admin/settings", label: "Settings", icon: Settings },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <DashboardShell nav={NAV} roles={["administrator", "super_administrator"]} title="Administration">
      {children}
    </DashboardShell>
  );
}

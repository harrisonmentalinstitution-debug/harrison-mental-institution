"use client";
import {
  CalendarDays,
  ClipboardList,
  CreditCard,
  LayoutDashboard,
  MessageSquare,
  NotebookPen,
  UserCircle,
} from "lucide-react";

import { DashboardShell, type NavItem } from "@/components/dashboard/dashboard-shell";

const NAV: NavItem[] = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { href: "/dashboard/assessments", label: "Assessments", icon: ClipboardList },
  { href: "/dashboard/appointments", label: "Appointments", icon: CalendarDays },
  { href: "/dashboard/messages", label: "Messages", icon: MessageSquare },
  { href: "/dashboard/mood", label: "Mood & Journal", icon: NotebookPen },
  { href: "/dashboard/billing", label: "Billing", icon: CreditCard },
  { href: "/dashboard/profile", label: "Profile", icon: UserCircle },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <DashboardShell nav={NAV} title="Patient Portal">
      {children}
    </DashboardShell>
  );
}

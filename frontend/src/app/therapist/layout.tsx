"use client";
import {
  CalendarDays,
  ClipboardCheck,
  Clock,
  LayoutDashboard,
  MessageSquare,
} from "lucide-react";

import { DashboardShell, type NavItem } from "@/components/dashboard/dashboard-shell";

const NAV: NavItem[] = [
  { href: "/therapist", label: "Overview", icon: LayoutDashboard },
  { href: "/therapist/review", label: "Review Center", icon: ClipboardCheck },
  { href: "/therapist/appointments", label: "Appointments", icon: CalendarDays },
  { href: "/therapist/availability", label: "Availability", icon: Clock },
  { href: "/therapist/messages", label: "Messages", icon: MessageSquare },
];

const ROLES = ["therapist", "psychiatrist", "psychologist", "administrator", "super_administrator"];

export default function TherapistLayout({ children }: { children: React.ReactNode }) {
  return (
    <DashboardShell nav={NAV} roles={ROLES} title="Clinician Portal">
      {children}
    </DashboardShell>
  );
}

"use client";
import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { MessagingCenter } from "@/components/dashboard/messaging-center";

export default function PatientMessages() {
  return (
    <div>
      <PageIntro title="Secure messages" description="Encrypted conversations with your care team." />
      <MessagingCenter />
    </div>
  );
}

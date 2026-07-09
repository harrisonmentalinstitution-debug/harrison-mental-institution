"use client";
import { PageIntro } from "@/components/dashboard/dashboard-shell";
import { MessagingCenter } from "@/components/dashboard/messaging-center";

export default function TherapistMessages() {
  return (
    <div>
      <PageIntro title="Secure messages" description="Encrypted conversations with your patients." />
      <MessagingCenter />
    </div>
  );
}

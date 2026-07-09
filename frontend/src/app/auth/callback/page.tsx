"use client";
import { Loader2 } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { tokenStore } from "@/lib/api";
import { primaryDashboard, useAuth } from "@/lib/auth";

export default function OAuthCallback() {
  const router = useRouter();
  const refreshUser = useAuth((s) => s.refreshUser);

  useEffect(() => {
    const hash = new URLSearchParams(window.location.hash.slice(1));
    const access = hash.get("access");
    const refresh = hash.get("refresh");
    if (access) {
      tokenStore.set(access, refresh ?? undefined);
      refreshUser().then(() => {
        const user = useAuth.getState().user;
        router.replace(primaryDashboard(user));
      });
    } else {
      router.replace("/login");
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="flex min-h-screen items-center justify-center">
      <Loader2 className="h-8 w-8 animate-spin text-soft-500" />
    </div>
  );
}

"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/lib/auth";

export function useGuard(roles?: string[]) {
  const router = useRouter();
  const { user, initialized } = useAuth();

  useEffect(() => {
    if (!initialized) return;
    if (!user) {
      router.replace("/login");
      return;
    }
    if (roles && roles.length > 0) {
      const ok = user.roles.some((r) => roles.includes(r.name));
      if (!ok) router.replace("/dashboard");
    }
  }, [user, initialized, roles, router]);

  return { user, ready: initialized && !!user };
}

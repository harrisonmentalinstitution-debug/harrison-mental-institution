import Image from "next/image";
import Link from "next/link";

import { cn } from "@/lib/utils";

export function Logo({
  className,
  showText = true,
  href = "/",
  variant = "default",
}: {
  className?: string;
  showText?: boolean;
  href?: string;
  variant?: "default" | "light";
}) {
  return (
    <Link href={href} className={cn("flex items-center gap-2.5", className)}>
      <Image
        src="/logo.png"
        alt="Harrison Mental Institution logo"
        width={44}
        height={44}
        className="h-10 w-10 rounded-xl object-contain"
        priority
      />
      {showText && (
        <span className="leading-tight">
          <span
            className={cn(
              "block font-semibold tracking-tight",
              variant === "light" ? "text-white" : "text-brand-800 dark:text-white",
            )}
          >
            Harrison
          </span>
          <span
            className={cn(
              "block text-[11px] uppercase tracking-widest",
              variant === "light" ? "text-white/70" : "text-soft-600 dark:text-soft-300",
            )}
          >
            Mental Institution
          </span>
        </span>
      )}
    </Link>
  );
}

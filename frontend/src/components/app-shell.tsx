"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  FlaskConical,
  LayoutDashboard,
  Network,
  Database,
  BookOpen,
  Microscope,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Disclaimer } from "@/components/disclaimer";

const NAV = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/datasets", label: "Dataset Explorer", icon: Database },
  { href: "/comparison", label: "Algorithm Comparison", icon: Network },
  { href: "/association", label: "Association Explorer", icon: Microscope },
  { href: "/experiments", label: "SSL Feasibility", icon: FlaskConical },
  { href: "/methodology", label: "Methodology", icon: BookOpen },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-60 shrink-0 flex-col bg-navy-900 text-navy-100 md:flex">
        <div className="border-b border-navy-700 px-5 py-5">
          <p className="text-sm font-semibold tracking-wide text-white">
            Allergy Pattern Discovery
          </p>
          <p className="mt-0.5 text-[11px] text-navy-300">
            Research &amp; education platform
          </p>
        </div>
        <nav className="flex-1 space-y-1 p-3" aria-label="Primary">
          {NAV.map(({ href, label, icon: Icon }) => {
            const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
            return (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
                  active
                    ? "bg-navy-700 font-medium text-white"
                    : "text-navy-200 hover:bg-navy-800 hover:text-white"
                )}
                aria-current={active ? "page" : undefined}
              >
                <Icon className="h-4 w-4" aria-hidden />
                {label}
              </Link>
            );
          })}
        </nav>
        <div className="border-t border-navy-700 p-4 text-[11px] leading-relaxed text-navy-300">
          Research tool only — not a medical diagnosis application.
          Association ≠ causation.
        </div>
        <div className="border-t border-navy-700 px-4 py-3">
          <Disclaimer className="border-navy-600 bg-navy-800 text-navy-200 [&_svg]:text-amber-300" />
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="border-b border-slate-200 bg-white px-4 py-3 md:hidden">
          <p className="text-sm font-semibold text-navy-900">
            Allergy Pattern Discovery
          </p>
        </header>
        <main className="flex-1 p-4 md:p-8">{children}</main>
      </div>
    </div>
  );
}

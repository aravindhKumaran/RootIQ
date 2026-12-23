
"use client";

import { usePathname } from "next/navigation";
import { Bell, Search, RefreshCw, ChevronRight } from "lucide-react";

const pageNames: Record<string, string> = {
  "/": "Overview",
  "/incidents": "Incidents",
  "/evaluations": "Evaluation Metrics",
  "/settings": "Settings",
};

export default function Header() {
  const pathname = usePathname();
  const currentPage = pageNames[pathname] ?? "Workspace";

  return (
    <header className="flex h-[72px] shrink-0 items-center justify-between border-b border-[var(--border)] bg-[var(--background)] px-8">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm">
        <span className="text-slate-500">RootIQ</span>
        <ChevronRight size={15} className="text-slate-600" />
        <span className="font-medium text-slate-200">{currentPage}</span>
      </div>

      {/* Header actions */}
      <div className="flex items-center gap-5">
        {/* Search */}
        <div className="flex h-9 w-[250px] items-center gap-2 rounded-md border border-[var(--border)] bg-[var(--surface)] px-3">
          <Search size={15} className="text-slate-500" />

          <input
            type="text"
            placeholder="Search anything..."
            className="w-full bg-transparent text-xs text-slate-200 outline-none placeholder:text-slate-500"
          />

          <span className="rounded border border-[var(--border)] px-1.5 py-0.5 text-[10px] text-slate-500">
            /
          </span>
        </div>

        {/* Refresh */}
        <button
          type="button"
          title="Refresh page"
          onClick={() => window.location.reload()}
          className="text-slate-400 transition-colors hover:text-white"
        >
          <RefreshCw size={17} />
        </button>

        {/* Notifications */}
        <button
          type="button"
          title="Notifications"
          className="relative text-slate-400 transition-colors hover:text-white"
        >
          <Bell size={18} />
          <span className="absolute -right-1 -top-1 h-2 w-2 rounded-full bg-blue-500" />
        </button>

        {/* User profile placeholder */}
        <div className="flex h-8 w-8 items-center justify-center rounded-full border border-blue-500/30 bg-blue-500/10 text-xs font-semibold text-blue-400">
          R
        </div>
      </div>
    </header>
  );
}

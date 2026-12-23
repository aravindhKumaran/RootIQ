
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  BarChart3,
  Database,
  LayoutDashboard,
  Settings,
  ShieldCheck,
} from "lucide-react";

const navigation = [
  {
    label: "Overview",
    href: "/",
    icon: LayoutDashboard,
  },
  {
    label: "Incidents",
    href: "/incidents",
    icon: Activity,
  },
  {
    label: "Evaluation Metrics",
    href: "/evaluations",
    icon: BarChart3,
  },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-screen w-[250px] shrink-0 flex-col border-r border-[var(--border)] bg-[var(--sidebar)]">
      {/* Brand */}
      <div className="flex h-[72px] items-center gap-3 border-b border-[var(--border)] px-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600">
          <ShieldCheck size={21} className="text-white" />
        </div>

        <div>
          <h1 className="text-lg font-semibold tracking-wide text-white">
            RootIQ
          </h1>
          <p className="text-[10px] tracking-[2px] text-slate-400">
            PIPELINE INTELLIGENCE
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 px-3 py-6">
        <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[1.5px] text-slate-500">
          Workspace
        </p>

        {navigation.map((item) => {
          const Icon = item.icon;
          const active =
            item.href === "/"
              ? pathname === "/"
              : pathname.startsWith(item.href);

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-md px-3 py-2.5 text-sm transition-colors ${
                active
                  ? "border border-blue-500/20 bg-blue-500/10 text-blue-400"
                  : "text-slate-400 hover:bg-white/5 hover:text-slate-100"
              }`}
            >
              <Icon size={18} strokeWidth={1.8} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* System Status */}
      <div className="border-t border-[var(--border)] p-4">
        <div className="mb-3 flex items-center gap-2">
          <Database size={15} className="text-slate-400" />
          <span className="text-xs font-medium text-slate-300">
            System Status
          </span>
        </div>

        <div className="rounded-md border border-[var(--border)] bg-white/[0.03] p-3">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400">API connection</span>
            <span className="text-[10px] text-amber-400">Not checked</span>
          </div>
        </div>

        <Link
          href="/settings"
          className="mt-4 flex items-center gap-2 px-2 text-xs text-slate-500 transition-colors hover:text-slate-300"
        >
          <Settings size={15} />
          Settings
        </Link>
      </div>
    </aside>
  );
}

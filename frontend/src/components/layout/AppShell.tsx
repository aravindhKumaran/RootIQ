
"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BriefcaseBusiness,
  ChevronLeft,
  ClipboardCheck,
  FileSearch,
  LayoutDashboard,
  Menu,
  Search,
  Settings,
  ShieldCheck,
  Bell,
  RefreshCw,
  BrainCircuit,
  Database,
} from "lucide-react";

import BackendHealth from "@/components/dashboard/BackendHealth";

const navigation = [
  {
    label: "MONITORING",
    items: [
      { name: "Overview", href: "/", icon: LayoutDashboard },
      { name: "Jobs", href: "/jobs", icon: BriefcaseBusiness },
      { name: "Job Runs", href: "/job-runs", icon: Activity },
      { name: "Incidents", href: "/incidents", icon: AlertTriangle },
    ],
  },
  {
    label: "INVESTIGATION",
    items: [
      { name: "Investigations", href: "/investigations", icon: BrainCircuit },
      { name: "Evidence Explorer", href: "/evidence", icon: FileSearch },
    ],
  },
  {
    label: "GOVERNANCE",
    items: [
      { name: "Human Reviews", href: "/human-reviews", icon: ClipboardCheck },
      { name: "Resolutions", href: "/resolutions", icon: ShieldCheck },
      { name: "Evaluations", href: "/evaluations", icon: BarChart3 },
    ],
  },
];

const pageTitles: Record<string, string> = {
  "/": "Overview",
  "/jobs": "Jobs",
  "/job-runs": "Job Runs",
  "/incidents": "Incidents",
  "/investigations": "Investigations",
  "/evidence": "Evidence Explorer",
  "/human-reviews": "Human Reviews",
  "/resolutions": "Resolutions",
  "/evaluations": "Evaluations",
  "/settings": "Settings",
};

export default function AppShell({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);
  const pageTitle = pageTitles[pathname] ?? "RootIQ";

  return (
    <div className="min-h-screen bg-[var(--background)] text-[var(--text-primary)]">

      {/* SIDEBAR */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex flex-col border-r border-[var(--border-subtle)] bg-[var(--sidebar)] transition-all duration-200 ${
          collapsed ? "w-[76px]" : "w-[282px]"
        }`}
      >
        {/* BRAND */}
        <div className="flex h-[66px] shrink-0 items-center justify-between border-b border-[var(--border-subtle)] px-5">
          <Link href="/" className="flex items-center gap-3 overflow-hidden">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-[var(--accent-border)] bg-[var(--accent-soft)] text-[var(--accent)]">
              <Database size={17} />
            </div>

            {!collapsed && (
              <div className="whitespace-nowrap">
                <div className="text-[15px] font-semibold tracking-wide text-[var(--text-primary)]">
                  RootIQ
                </div>
                <div className="mt-0.5 text-[9px] font-medium tracking-[1.4px] text-[var(--text-muted)]">
                  INTELLIGENT OPERATIONS
                </div>
              </div>
            )}
          </Link>

          <button
            onClick={() => setCollapsed(!collapsed)}
            className="rounded-md p-1.5 text-[var(--text-muted)] transition hover:bg-[var(--surface-hover)] hover:text-[var(--text-primary)]"
            aria-label="Toggle sidebar"
          >
            {collapsed ? <Menu size={16} /> : <ChevronLeft size={16} />}
          </button>
        </div>

        {/* NAVIGATION */}
        <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-5">
          {navigation.map((section) => (
            <div key={section.label}>
              {!collapsed && (
                <div className="mb-2 px-3 text-[9px] font-semibold tracking-[1.35px] text-[var(--text-muted)]">
                  {section.label}
                </div>
              )}

              <div className="space-y-0.5">
                {section.items.map((item) => {
                  const Icon = item.icon;

                  const active =
                    item.href === "/"
                      ? pathname === "/"
                      : pathname === item.href ||
                        pathname.startsWith(`${item.href}/`);

                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      title={collapsed ? item.name : undefined}
                      className={`rq-nav-item flex h-[36px] items-center gap-3 rounded-md px-3 text-[12px] ${
                        active ? "active" : ""
                      }`}
                    >
                      <Icon size={16} className="shrink-0" />
                      {!collapsed && (
                        <span className="whitespace-nowrap">{item.name}</span>
                      )}
                    </Link>
                  );
                })}
              </div>
            </div>
          ))}

          <div>
            {!collapsed && (
              <div className="mb-2 px-3 text-[9px] font-semibold tracking-[1.35px] text-[var(--text-muted)]">
                SYSTEM
              </div>
            )}

            <Link
              href="/settings"
              title={collapsed ? "Settings" : undefined}
              className={`rq-nav-item flex h-[36px] items-center gap-3 rounded-md px-3 text-[12px] ${
                pathname === "/settings" ? "active" : ""
              }`}
            >
              <Settings size={16} className="shrink-0" />
              {!collapsed && "Settings"}
            </Link>
          </div>
        </nav>

        {/* SIDEBAR FOOTER */}
        {!collapsed && (
          <div className="border-t border-[var(--border-subtle)] px-5 py-3">
            <div className="flex items-center gap-2 text-[10px] text-[var(--text-muted)]">
              <span className="status-dot bg-[var(--success)]" />
              RootIQ Platform
              <span className="ml-auto">v1.0</span>
            </div>
          </div>
        )}
      </aside>

      {/* MAIN AREA */}
      <div
        className={`min-h-screen min-w-0 transition-all duration-200 ${
          collapsed ? "ml-[76px]" : "ml-[282px]"
        }`}
      >
        {/* TOP HEADER */}
        <header className="sticky top-0 z-30 flex h-[66px] items-center justify-between border-b border-[var(--border-subtle)] bg-[var(--header)] px-6">
          <div className="flex items-center gap-2 text-[12px]">
            <span className="text-[var(--text-muted)]">RootIQ</span>
            <span className="text-[var(--text-disabled)]">/</span>
            <span className="font-medium text-[var(--text-primary)]">
              {pageTitle}
            </span>
          </div>

          {/* HEADER ACTIONS */}
          <div className="flex items-center gap-2.5">
            {/* SEARCH */}
            <div className="flex h-8 w-[210px] items-center gap-2 rounded-md border border-[var(--border)] bg-[var(--surface)] px-3">
              <Search size={14} className="text-[var(--text-muted)]" />
              <input
                type="text"
                placeholder="Search..."
                className="w-full bg-transparent text-[11px] text-[var(--text-primary)] outline-none placeholder:text-[var(--text-muted)]"
              />
              <span className="text-[9px] text-[var(--text-muted)]">
                ⌘ K
              </span>
            </div>

            {/* REFRESH */}
            <button
              className="rounded-md border border-[var(--border)] p-2 text-[var(--text-secondary)] transition hover:bg-[var(--surface-hover)] hover:text-white"
              title="Refresh"
            >
              <RefreshCw size={14} />
            </button>

            {/* NOTIFICATIONS */}
            <button
              className="relative rounded-md border border-[var(--border)] p-2 text-[var(--text-secondary)] transition hover:bg-[var(--surface-hover)] hover:text-white"
              title="Notifications"
            >
              <Bell size={14} />
              <span className="absolute right-1.5 top-1.5 h-1.5 w-1.5 rounded-full bg-[var(--accent)]" />
            </button>

            {/* BACKEND HEALTH */}
            <BackendHealth compact />

            {/* PROFILE */}
            <div className="ml-1 flex h-8 w-8 items-center justify-center rounded-full border border-[var(--border)] bg-[var(--surface-raised)] text-[11px] font-semibold text-[var(--text-primary)]">
              R
            </div>
          </div>
        </header>

        {/* PAGE CONTENT */}
        <main className="px-6 py-5">
          {children}
        </main>
      </div>
    </div>
  );
}

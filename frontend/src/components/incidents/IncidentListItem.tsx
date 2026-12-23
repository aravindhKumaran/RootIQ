
"use client";

import type { Incident } from "@/lib/api";

interface IncidentListItemProps {
  incident: Incident;
  selected: boolean;
  onClick: () => void;
}

const severityStyles: Record<string, string> = {
  critical: "border-rose-500/30 bg-rose-500/10 text-rose-400",
  high: "border-orange-500/30 bg-orange-500/10 text-orange-400",
  medium: "border-amber-500/30 bg-amber-500/10 text-amber-400",
  low: "border-slate-500/30 bg-slate-500/10 text-slate-400",
};

const statusStyles: Record<string, string> = {
  open: "bg-amber-400",
  investigating: "bg-blue-400",
  under_review: "bg-amber-400",
  resolved: "bg-emerald-400",
  closed: "bg-slate-400",
};

const statusLabels: Record<string, string> = {
  open: "Open",
  investigating: "Investigating",
  under_review: "Awaiting review",
  resolved: "Resolved",
  closed: "Closed",
};

function formatDate(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return date.toLocaleString("en-IN", {
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

export default function IncidentListItem({
  incident,
  selected,
  onClick,
}: IncidentListItemProps) {
  const severity = incident.severity.toLowerCase();
  const status = incident.status.toLowerCase();

  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={selected}
      className={`w-full border-b border-[var(--border)] px-3.5 py-3.5 text-left transition-colors ${
        selected
          ? "rounded-lg border border-amber-500/40 bg-[var(--surface-raised)]"
          : "border-transparent hover:bg-white/[0.025]"
      }`}
    >
      <div className="flex items-center justify-between gap-3">
        <span className="font-mono text-[11px] text-[var(--text-secondary)]">
          INC-{String(incident.id).padStart(4, "0")}
        </span>

        <span
          className={`rounded-md border px-2 py-1 text-[9px] font-semibold uppercase tracking-wide ${
            severityStyles[severity] ??
            "border-[var(--border)] text-[var(--text-secondary)]"
          }`}
        >
          {severity}
        </span>
      </div>

      <h3 className="mt-2.5 line-clamp-2 text-[13px] font-semibold leading-[1.45] text-[var(--text-primary)]">
        {incident.title}
      </h3>

      <div className="mt-3 flex items-center justify-between gap-2">
        <div className="flex min-w-0 items-center gap-2">
          <span
            className={`h-1.5 w-1.5 shrink-0 rounded-full ${
              statusStyles[status] ?? "bg-slate-400"
            }`}
          />

          <span className="truncate text-[10px] text-[var(--text-secondary)]">
            {statusLabels[status] ?? status.replace(/_/g, " ")}
          </span>
        </div>

        <span className="shrink-0 font-mono text-[10px] text-[var(--text-muted)]">
          {formatDate(incident.created_at)}
        </span>
      </div>
    </button>
  );
}

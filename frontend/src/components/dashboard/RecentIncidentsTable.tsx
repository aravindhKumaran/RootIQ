
"use client";

import type { Incident } from "@/lib/api";

interface RecentIncidentsTableProps {
  incidents: Incident[];
}

const severityStyles: Record<string, string> = {
  critical: "bg-rose-500/10 text-rose-400 border-rose-500/20",
  high: "bg-orange-500/10 text-orange-400 border-orange-500/20",
  medium: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  low: "bg-blue-500/10 text-blue-400 border-blue-500/20",
};

const statusStyles: Record<string, string> = {
  open: "bg-rose-500/10 text-rose-400 border-rose-500/20",
  investigating: "bg-blue-500/10 text-blue-400 border-blue-500/20",
  under_review: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  resolved: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
  closed: "bg-slate-500/10 text-slate-400 border-slate-500/20",
};

function formatDate(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return date.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function formatLabel(value: string): string {
  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export default function RecentIncidentsTable({
  incidents,
}: RecentIncidentsTableProps) {
  const recentIncidents = [...incidents]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    )
    .slice(0, 8);

  return (
    <section className="min-w-0 overflow-hidden rounded-xl border border-[var(--border)] bg-[var(--surface)]">
      <div className="flex items-center justify-between border-b border-[var(--border)] px-4 py-4">
        <div>
          <h2 className="text-sm font-semibold text-[var(--text-primary)]">
            Recent Incidents
          </h2>

          <p className="mt-1 text-xs text-[var(--text-secondary)]">
            Latest pipeline incidents recorded by RootIQ
          </p>
        </div>

        <span className="rounded-md border border-[var(--border)] bg-[var(--background)] px-2.5 py-1 text-[10px] font-medium text-[var(--text-secondary)]">
          Latest 8
        </span>
      </div>

      {recentIncidents.length === 0 ? (
        <div className="flex min-h-[150px] items-center justify-center px-4 text-center text-xs text-[var(--text-muted)]">
          No incidents available.
        </div>
      ) : (
        <div className="w-full overflow-x-auto">
          <table className="w-full min-w-[720px] border-collapse text-left">
            <thead>
              <tr className="border-b border-[var(--border)] bg-[var(--background)]/50">
                <th className="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Incident ID
                </th>

                <th className="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Title
                </th>

                <th className="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Severity
                </th>

                <th className="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Status
                </th>

                <th className="px-4 py-3 text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                  Created At
                </th>
              </tr>
            </thead>

            <tbody>
              {recentIncidents.map((incident) => {
                const severity = incident.severity.toLowerCase();
                const status = incident.status.toLowerCase();

                return (
                  <tr
                    key={incident.id}
                    className="border-b border-[var(--border)] last:border-b-0 transition-colors hover:bg-white/[0.02]"
                  >
                    <td className="whitespace-nowrap px-4 py-3 text-xs font-medium text-[var(--text-secondary)]">
                      #{incident.id}
                    </td>

                    <td className="max-w-[320px] px-4 py-3">
                      <p className="truncate text-xs font-medium text-[var(--text-primary)]">
                        {incident.title}
                      </p>
                    </td>

                    <td className="whitespace-nowrap px-4 py-3">
                      <span
                        className={`inline-flex rounded-md border px-2 py-1 text-[10px] font-medium ${
                          severityStyles[severity] ??
                          "border-[var(--border)] bg-[var(--background)] text-[var(--text-secondary)]"
                        }`}
                      >
                        {formatLabel(severity)}
                      </span>
                    </td>

                    <td className="whitespace-nowrap px-4 py-3">
                      <span
                        className={`inline-flex rounded-md border px-2 py-1 text-[10px] font-medium ${
                          statusStyles[status] ??
                          "border-[var(--border)] bg-[var(--background)] text-[var(--text-secondary)]"
                        }`}
                      >
                        {formatLabel(status)}
                      </span>
                    </td>

                    <td className="whitespace-nowrap px-4 py-3 text-xs text-[var(--text-secondary)]">
                      {formatDate(incident.created_at)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

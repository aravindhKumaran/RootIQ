
"use client";

import type { Incident } from "@/lib/api";
import IncidentListItem from "./IncidentListItem";

interface IncidentListProps {
  incidents: Incident[];
  selectedIncidentId: number | null;
  onSelectIncident: (incidentId: number) => void;
  loading: boolean;
}

export default function IncidentList({
  incidents,
  selectedIncidentId,
  onSelectIncident,
  loading,
}: IncidentListProps) {
  const sortedIncidents = [...incidents].sort(
    (a, b) =>
      new Date(b.created_at).getTime() -
      new Date(a.created_at).getTime()
  );

  const awaitingReviewCount = incidents.filter(
    (incident) => incident.status === "under_review"
  ).length;

  return (
    <section className="flex h-full min-h-0 flex-col border-r border-[var(--border)] bg-[var(--background)]">
      {/* LIST HEADER */}
      <div className="flex h-[58px] shrink-0 items-center justify-between border-b border-[var(--border)] px-4">
        <h2 className="text-[13px] font-semibold text-[var(--text-primary)]">
          Incidents
        </h2>

        <span className="text-[10px] text-[var(--text-secondary)]">
          {awaitingReviewCount} awaiting review
        </span>
      </div>

      {/* INCIDENT ITEMS */}
      <div className="min-h-0 flex-1 overflow-y-auto px-2 py-2">
        {loading && incidents.length === 0 ? (
          <div className="space-y-3 p-2">
            {[1, 2, 3].map((item) => (
              <div
                key={item}
                className="h-[125px] animate-pulse rounded-lg border border-[var(--border)] bg-[var(--surface)]"
              />
            ))}
          </div>
        ) : sortedIncidents.length === 0 ? (
          <div className="flex h-40 items-center justify-center px-5 text-center text-[11px] text-[var(--text-muted)]">
            No incidents available.
          </div>
        ) : (
          <div className="space-y-1">
            {sortedIncidents.map((incident) => (
              <IncidentListItem
                key={incident.id}
                incident={incident}
                selected={selectedIncidentId === incident.id}
                onClick={() => onSelectIncident(incident.id)}
              />
            ))}
          </div>
        )}
      </div>

      {/* LIST FOOTER */}
      <div className="shrink-0 border-t border-[var(--border)] px-4 py-2.5">
        <p className="text-[10px] text-[var(--text-muted)]">
          {incidents.length} incidents recorded
        </p>
      </div>
    </section>
  );
}

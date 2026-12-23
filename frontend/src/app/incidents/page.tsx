
"use client";

import { useCallback, useEffect, useState } from "react";
import { AlertCircle, RefreshCw } from "lucide-react";

import {
  getAllIncidents,
  type Incident,
  type HumanReview,
} from "@/lib/api";

import {
  getIncidentWorkspace,
  type IncidentWorkspaceData,
} from "@/lib/incidents";

import IncidentList from "@/components/incidents/IncidentList";
import IncidentDetail from "@/components/incidents/IncidentDetail";

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedIncidentId, setSelectedIncidentId] = useState<number | null>(null);

  const [workspace, setWorkspace] = useState<IncidentWorkspaceData | null>(null);

  const [listLoading, setListLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);

  const [error, setError] = useState("");

  // --------------------------------------------------
  // LOAD INCIDENTS
  // --------------------------------------------------

  const loadIncidents = useCallback(async () => {
    setListLoading(true);
    setError("");

    try {
      const result = await getAllIncidents();

      const sorted = [...result].sort(
        (a, b) =>
          new Date(b.created_at).getTime() -
          new Date(a.created_at).getTime()
      );

      setIncidents(sorted);

      // Read the requested incident from the URL.
      const searchParams = new URLSearchParams(window.location.search);
      const requestedId = Number(searchParams.get("incidentId"));

      const requestedIncident = sorted.find(
        (item) =>
          item.id === requestedId &&
          Number.isInteger(requestedId) &&
          requestedId > 0
      );

      setSelectedIncidentId((current) => {
        // URL selection takes priority.
        if (requestedIncident) {
          return requestedIncident.id;
        }

        // Preserve the current selection when possible.
        if (
          current !== null &&
          sorted.some((item) => item.id === current)
        ) {
          return current;
        }

        // Otherwise select the newest incident.
        return sorted[0]?.id ?? null;
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load incidents."
      );
    } finally {
      setListLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadIncidents();
  }, [loadIncidents]);

  // --------------------------------------------------
  // LOAD SELECTED INCIDENT WORKSPACE
  // --------------------------------------------------

  useEffect(() => {
    if (selectedIncidentId === null) {
      setWorkspace(null);
      return;
    }

    let cancelled = false;

    async function loadWorkspace() {
      setDetailLoading(true);
      setWorkspace(null);

      try {
        const result = await getIncidentWorkspace(selectedIncidentId);

        if (!cancelled) {
          setWorkspace(result);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load incident details."
          );
        }
      } finally {
        if (!cancelled) {
          setDetailLoading(false);
        }
      }
    }

    void loadWorkspace();

    return () => {
      cancelled = true;
    };
  }, [selectedIncidentId]);

  // --------------------------------------------------
  // HUMAN REVIEW CALLBACK
  // --------------------------------------------------

  function handleReviewSubmitted(_review: HumanReview) {
    // Review history is updated locally by IncidentDetail.
    // The incident list remains unchanged until the backend updates its status.
  }

  // --------------------------------------------------
  // PAGE
  // --------------------------------------------------

  return (
    <div className="-mx-6 -my-5 flex h-[calc(100vh-var(--header-height))] min-h-0 overflow-hidden">

      {/* INCIDENT LIST */}
      <aside className="w-[340px] shrink-0 border-r border-[var(--border)] bg-[var(--surface)]">
        <IncidentList
          incidents={incidents}
          selectedIncidentId={selectedIncidentId}
          onSelectIncident={setSelectedIncidentId}
          loading={listLoading}
        />
      </aside>

      {/* INCIDENT WORKSPACE */}
      <main className="flex min-w-0 flex-1 flex-col bg-[var(--background)]">
        <div className="flex h-[49px] shrink-0 items-center justify-between border-b border-[var(--border)] px-5">
          <div>
            <h2 className="text-[12px] font-semibold text-[var(--text-primary)]">
              Incident Workspace
            </h2>
            <p className="text-[9px] text-[var(--text-muted)]">
              Investigation and resolution
            </p>
          </div>

          <button
            type="button"
            onClick={loadIncidents}
            disabled={listLoading}
            className="flex items-center gap-2 rounded-md border border-[var(--border)] px-3 py-1.5 text-[10px] text-[var(--text-secondary)] transition hover:bg-[var(--surface-raised)] disabled:opacity-50"
          >
            <RefreshCw
              size={12}
              className={listLoading ? "animate-spin" : ""}
            />
            Refresh
          </button>
        </div>

        {error && (
          <div className="flex items-center gap-2 border-b border-rose-500/20 bg-rose-500/5 px-5 py-2.5 text-[11px] text-rose-400">
            <AlertCircle size={14} />
            {error}
          </div>
        )}

        <div className="min-h-0 flex-1">
          <IncidentDetail
            data={workspace}
            loading={detailLoading}
            onReviewSubmitted={handleReviewSubmitted}
          />
        </div>
      </main>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";

import {
  AlertTriangle,
  CalendarDays,
  ChevronDown,
  ChevronRight,
  Clock3,
  ExternalLink,
  GitBranch,
  Hash,
  Server,
  Workflow,
} from "lucide-react";

import type { HumanReview } from "@/lib/api";
import type { IncidentWorkspaceData } from "@/lib/incidents";

import FailureOutput from "./FailureOutput";
import RootCauseAnalysis from "./RootCauseAnalysis";
import HumanReviewPanel from "./HumanReviewPanel";

interface IncidentDetailProps {
  data: IncidentWorkspaceData | null;
  loading: boolean;
  onReviewSubmitted?: (review: HumanReview) => void;
}

const severityStyles: Record<string, string> = {
  critical: "border-rose-500/30 bg-rose-500/10 text-rose-400",
  high: "border-orange-500/30 bg-orange-500/10 text-orange-400",
  medium: "border-amber-500/30 bg-amber-500/10 text-amber-400",
  low: "border-blue-500/30 bg-blue-500/10 text-blue-400",
};

const statusStyles: Record<string, string> = {
  open: "border-amber-500/30 bg-amber-500/10 text-amber-400",
  investigating: "border-blue-500/30 bg-blue-500/10 text-blue-400",
  under_review: "border-violet-500/30 bg-violet-500/10 text-violet-400",
  resolved: "border-emerald-500/30 bg-emerald-500/10 text-emerald-400",
  closed: "border-slate-500/30 bg-slate-500/10 text-slate-400",
};

function formatLabel(value: string): string {
  return value.replace(/_/g, " ").replace(/\b\w/g, (letter) =>
    letter.toUpperCase()
  );
}

function formatDate(value: string | null): string {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "—";

  return date.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function getDuration(start: string | null, end: string | null): string {
  if (!start || !end) return "—";

  const duration = new Date(end).getTime() - new Date(start).getTime();

  if (!Number.isFinite(duration) || duration < 0) return "—";

  if (duration < 1000) return `${duration} ms`;

  const seconds = Math.floor(duration / 1000);

  if (seconds < 60) return `${seconds}s`;

  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;

  return `${minutes}m ${remainingSeconds}s`;
}

function MetadataItem({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ElementType;
  label: string;
  value: string;
}) {
  return (
    <div className="min-w-0">
      <div className="flex items-center gap-1.5 text-[9px] uppercase tracking-wider text-[var(--text-muted)]">
        <Icon size={11} />
        {label}
      </div>

      <p className="mt-1.5 break-words text-[11px] font-medium leading-relaxed text-[var(--text-primary)]">
        {value}
      </p>
    </div>
  );
}

function ExpandableHistory({
  title,
  count,
  children,
}: {
  title: string;
  count: number;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(false);

  return (
    <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
      <button
        type="button"
        onClick={() => setOpen((current) => !current)}
        aria-expanded={open}
        className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left transition hover:bg-[var(--surface-raised)]"
      >
        <span className="flex items-center gap-2">
          {open ? (
            <ChevronDown size={14} className="text-[var(--accent)]" />
          ) : (
            <ChevronRight size={14} className="text-[var(--accent)]" />
          )}

          <span className="text-[11px] font-semibold text-[var(--text-primary)]">
            {title}
          </span>
        </span>

        <span className="rounded border border-[var(--border)] px-2 py-0.5 text-[9px] text-[var(--text-muted)]">
          {count}
        </span>
      </button>

      {open && (
        <div className="border-t border-[var(--border)]">
          {children}
        </div>
      )}
    </section>
  );
}

export default function IncidentDetail({
  data,
  loading,
  onReviewSubmitted,
}: IncidentDetailProps) {
  const [reviews, setReviews] = useState<HumanReview[]>([]);

  useEffect(() => {
    setReviews(data?.humanReviews ?? []);
  }, [data]);

  function handleReviewSubmitted(review: HumanReview) {
    setReviews((current) => [
      review,
      ...current.filter((item) => item.id !== review.id),
    ]);

    onReviewSubmitted?.(review);
  }

  if (loading && !data) {
    return (
      <div className="space-y-4 p-5">
        <div className="h-6 w-2/3 animate-pulse rounded bg-[var(--surface-raised)]" />
        <div className="h-24 animate-pulse rounded-lg bg-[var(--surface)]" />
        <div className="h-48 animate-pulse rounded-lg bg-[var(--surface)]" />
      </div>
    );
  }

  if (!data) {
    return (
      <div className="flex h-full min-h-[400px] items-center justify-center p-6 text-center">
        <div>
          <AlertTriangle
            size={28}
            className="mx-auto text-[var(--text-muted)]"
          />

          <p className="mt-3 text-[13px] font-medium text-[var(--text-primary)]">
            Select an incident
          </p>

          <p className="mt-1 text-[11px] text-[var(--text-muted)]">
            Choose an incident from the list to inspect its details.
          </p>
        </div>
      </div>
    );
  }

  const { incident, job, jobRun, investigations } = data;

  const investigation = investigations[0] ?? null;

  const severity = incident.severity.toLowerCase();
  const status = incident.status.toLowerCase();

  return (
    <div className="flex h-full min-h-0 flex-col">
      {/* INCIDENT HEADER + EXECUTION DETAILS */}
      <div className="shrink-0 border-b border-[var(--border)] px-5 py-4">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-[minmax(0,1fr)_380px] md:gap-4">
          {/* LEFT: INCIDENT HEADER */}
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-[10px] text-[var(--text-muted)]">
                INC-{String(incident.id).padStart(4, "0")}
              </span>

              <span
                className={`rounded-md border px-2 py-1 text-[9px] font-semibold uppercase ${
                  severityStyles[severity] ??
                  "border-[var(--border)] text-[var(--text-secondary)]"
                }`}
              >
                {severity}
              </span>

              <span
                className={`rounded-md border px-2 py-1 text-[9px] font-semibold ${
                  statusStyles[status] ??
                  "border-[var(--border)] text-[var(--text-secondary)]"
                }`}
              >
                {formatLabel(status)}
              </span>
            </div>

            <h1 className="mt-3 text-[18px] font-semibold tracking-tight text-[var(--text-primary)]">
              {incident.title}
            </h1>

            {incident.description && (
              <p className="mt-2 max-w-4xl whitespace-pre-wrap text-[11px] leading-[1.7] text-[var(--text-secondary)]">
                {incident.description}
              </p>
            )}

            <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-2 text-[10px] text-[var(--text-muted)]">
              <span className="flex items-center gap-1.5">
                <CalendarDays size={12} />
                Created {formatDate(incident.created_at)}
              </span>

              <span className="flex items-center gap-1.5">
                <Clock3 size={12} />
                Updated {formatDate(incident.updated_at)}
              </span>
            </div>
          </div>

          {/* RIGHT: EXECUTION DETAILS */}
          <div className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3">
            <h3 className="mb-3 text-[9px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
              Execution Details
            </h3>

            <div className="grid grid-cols-2 gap-x-5 gap-y-4">
              <MetadataItem
                icon={Workflow}
                label="Pipeline Job"
                value={job?.job_name ?? "Unavailable"}
              />

              <MetadataItem
                icon={Server}
                label="Environment"
                value={job?.environment ?? "Unavailable"}
              />

              <MetadataItem
                icon={Hash}
                label="External Run ID"
                value={jobRun?.external_run_id ?? String(incident.job_run_id)}
              />

              <MetadataItem
                icon={Clock3}
                label="Execution Duration"
                value={getDuration(
                  jobRun?.started_at ?? null,
                  jobRun?.ended_at ?? null
                )}
              />
            </div>
          </div>
        </div>
      </div>

      {/* SCROLLABLE DETAIL CONTENT */}
      <div className="min-h-0 flex-1 space-y-4 overflow-y-auto p-5">
        {/* FAILURE OUTPUT */}
        <FailureOutput jobRun={jobRun} />

        {/* AI INVESTIGATION */}
        <RootCauseAnalysis investigation={investigation} />

        {/* INVESTIGATION HISTORY */}
        <ExpandableHistory
          title="Investigation History"
          count={investigations.length}
        >
          {investigations.length === 0 ? (
            <p className="px-4 py-5 text-[11px] text-[var(--text-muted)]">
              No investigation records available.
            </p>
          ) : (
            <div className="divide-y divide-[var(--border)]">
              {investigations.map((item) => (
                <div
                  key={item.id}
                  className="flex flex-wrap items-center justify-between gap-3 px-4 py-3"
                >
                  <div>
                    <p className="text-[11px] font-medium text-[var(--text-primary)]">
                      {item.model_provider} · {item.model_name}
                    </p>

                    <p className="mt-1 text-[10px] text-[var(--text-muted)]">
                      Investigation #{item.id} · {formatDate(item.created_at)}
                    </p>
                  </div>

                  <span className="rounded border border-[var(--border)] px-2 py-1 text-[9px] text-[var(--text-secondary)]">
                    {formatLabel(item.investigation_status)}
                  </span>
                </div>
              ))}
            </div>
          )}
        </ExpandableHistory>

        {/* REVIEW HISTORY */}
        <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
          <div className="border-b border-[var(--border)] px-4 py-3">
            <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
              Review History
            </h3>
          </div>

          {reviews.length === 0 ? (
            <p className="px-4 py-5 text-[11px] text-[var(--text-muted)]">
              No human review decisions recorded.
            </p>
          ) : (
            <div className="divide-y divide-[var(--border)]">
              {reviews.map((review) => (
                <div key={review.id} className="px-4 py-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="text-[11px] font-medium text-[var(--text-primary)]">
                      {formatLabel(review.decision)}
                    </p>

                    <span className="text-[10px] text-[var(--text-muted)]">
                      {formatDate(review.reviewed_at)}
                    </span>
                  </div>

                  <p className="mt-1 text-[10px] text-[var(--text-secondary)]">
                    Reviewer: {review.reviewer_identifier}
                  </p>

                  {review.feedback && (
                    <p className="mt-2 whitespace-pre-wrap text-[11px] leading-relaxed text-[var(--text-secondary)]">
                      {review.feedback}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>

        {/* EXTERNAL RUN LINK */}
        {jobRun?.run_url && (
          <a
            href={jobRun.run_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 text-[10px] font-medium text-[var(--accent)] hover:underline"
          >
            Open pipeline execution
            <ExternalLink size={12} />
          </a>
        )}

        {job && (
          <div className="flex items-center gap-2 text-[10px] text-[var(--text-muted)]">
            <GitBranch size={12} />
            {job.source_platform} · {job.external_job_id}
          </div>
        )}

        {/* HUMAN REVIEW */}
        <HumanReviewPanel
          incident={incident}
          investigation={investigation}
          humanReviews={reviews}
          onReviewSubmitted={handleReviewSubmitted}
        />
      </div>
    </div>
  );
}
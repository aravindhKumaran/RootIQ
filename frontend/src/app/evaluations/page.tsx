
"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  RefreshCw,
  ClipboardCheck,
  TrendingUp,
  CheckCircle2,
  AlertTriangle,
  Clock,
} from "lucide-react";

import {
  getAllEvaluations,
  type Evaluation,
} from "@/lib/api";

// --------------------------------------------------
// HELPERS
// --------------------------------------------------

function formatDate(value: string) {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "—";

  return date.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function getScoreColor(percentage: number) {
  if (percentage >= 80) return "text-emerald-400";
  if (percentage >= 60) return "text-amber-400";
  return "text-rose-400";
}

function getStatusStyle(status: Evaluation["evaluation_status"]) {
  if (status === "completed") {
    return "border-emerald-500/20 bg-emerald-500/10 text-emerald-400";
  }

  return "border-amber-500/20 bg-amber-500/10 text-amber-400";
}

function getTypeStyle(type: Evaluation["evaluation_type"]) {
  switch (type) {
    case "automated":
      return "border-blue-500/20 bg-blue-500/10 text-blue-400";
    case "manual":
      return "border-violet-500/20 bg-violet-500/10 text-violet-400";
    case "human":
      return "border-cyan-500/20 bg-cyan-500/10 text-cyan-400";
    default:
      return "border-[var(--border)] bg-[var(--surface-raised)] text-[var(--text-secondary)]";
  }
}

// --------------------------------------------------
// METRIC CARD
// --------------------------------------------------

function MetricCard({
  label,
  value,
  description,
  icon: Icon,
  iconColor,
}: {
  label: string;
  value: string | number;
  description: string;
  icon: typeof ClipboardCheck;
  iconColor: string;
}) {
  return (
    <div className="min-w-0 rounded-lg border border-[var(--border)] bg-[var(--surface)] p-4">
      <div className="flex items-center justify-between">
        <p className="text-[10px] font-medium text-[var(--text-muted)]">
          {label}
        </p>
        <Icon size={15} className={iconColor} />
      </div>

      <p className="mt-3 text-[25px] font-semibold tracking-tight text-[var(--text-primary)]">
        {value}
      </p>

      <p className="mt-1 text-[9px] text-[var(--text-muted)]">
        {description}
      </p>
    </div>
  );
}

// --------------------------------------------------
// EVALUATIONS PAGE
// --------------------------------------------------

export default function EvaluationsPage() {
  const [evaluations, setEvaluations] = useState<Evaluation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // --------------------------------------------------
  // LOAD EVALUATIONS
  // --------------------------------------------------

  const loadEvaluations = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await getAllEvaluations();

      const sorted = [...result].sort(
        (a, b) =>
          new Date(b.evaluated_at).getTime() -
          new Date(a.evaluated_at).getTime()
      );

      setEvaluations(sorted);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load evaluations."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadEvaluations();
  }, [loadEvaluations]);

  // --------------------------------------------------
  // METRICS
  // --------------------------------------------------

  const metrics = useMemo(() => {
    const total = evaluations.length;

    const averageScore =
      total > 0
        ? evaluations.reduce(
            (sum, item) => sum + item.percentage,
            0
          ) / total
        : 0;

    const passed = evaluations.filter(
      (item) => item.percentage >= 80
    ).length;

    const passRate =
      total > 0 ? (passed / total) * 100 : 0;

    const criticalIssues = evaluations.filter(
      (item) => item.has_critical_issues
    ).length;

    return {
      total,
      averageScore,
      passRate,
      criticalIssues,
    };
  }, [evaluations]);

  // --------------------------------------------------
  // RENDER
  // --------------------------------------------------

  return (
    <div className="flex h-[calc(100vh-var(--header-height))] min-h-0 flex-col overflow-hidden bg-[var(--background)]">

      {/* PAGE HEADER */}

      <div className="flex shrink-0 items-center justify-between border-b border-[var(--border)] px-6 py-4">
        <div>
          <h1 className="text-[15px] font-semibold text-[var(--text-primary)]">
            Evaluations
          </h1>

          <p className="mt-1 text-[10px] text-[var(--text-muted)]">
            Investigation quality, scoring and evaluation history
          </p>
        </div>

        <button
          type="button"
          onClick={loadEvaluations}
          disabled={loading}
          className="flex items-center gap-2 rounded-md border border-[var(--border)] px-3 py-2 text-[10px] font-medium text-[var(--text-secondary)] transition hover:bg-[var(--surface-raised)] disabled:opacity-50"
        >
          <RefreshCw
            size={12}
            className={loading ? "animate-spin" : ""}
          />
          Refresh
        </button>
      </div>

      {/* ERROR */}

      {error && (
        <div className="flex shrink-0 items-center gap-2 border-b border-rose-500/20 bg-rose-500/5 px-6 py-3 text-[11px] text-rose-400">
          <AlertCircle size={14} />
          {error}
        </div>
      )}

      {/* PAGE CONTENT */}

      <div className="min-h-0 flex-1 space-y-5 overflow-y-auto p-6">

        {/* EVALUATION OVERVIEW */}

        <section>
          <div className="mb-3">
            <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
              Evaluation Overview
            </h2>

            <p className="mt-1 text-[9px] text-[var(--text-muted)]">
              Summary of persisted investigation evaluations
            </p>
          </div>

          <div className="grid grid-cols-4 gap-3">
            <MetricCard
              label="Total Evaluations"
              value={loading ? "—" : metrics.total}
              description="All recorded evaluations"
              icon={ClipboardCheck}
              iconColor="text-blue-400"
            />

            <MetricCard
              label="Average Score"
              value={
                loading
                  ? "—"
                  : `${metrics.averageScore.toFixed(1)}%`
              }
              description="Average evaluation percentage"
              icon={TrendingUp}
              iconColor="text-violet-400"
            />

            <MetricCard
              label="Pass Rate"
              value={
                loading
                  ? "—"
                  : `${metrics.passRate.toFixed(1)}%`
              }
              description="Evaluations scoring 80% or higher"
              icon={CheckCircle2}
              iconColor="text-emerald-400"
            />

            <MetricCard
              label="Critical Issues"
              value={loading ? "—" : metrics.criticalIssues}
              description="Evaluations containing critical issues"
              icon={AlertTriangle}
              iconColor="text-rose-400"
            />
          </div>
        </section>

        {/* EVALUATION HISTORY */}

        <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">

          {/* HISTORY HEADER */}

          <div className="flex items-center justify-between border-b border-[var(--border)] px-4 py-3">
            <div>
              <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
                Evaluation History
              </h2>

              <p className="mt-1 text-[9px] text-[var(--text-muted)]">
                Select an evaluation to inspect its detailed results
              </p>
            </div>

            <span className="rounded-md border border-[var(--border)] px-2 py-1 text-[9px] text-[var(--text-muted)]">
              {loading
                ? "Loading..."
                : `${evaluations.length} records`}
            </span>
          </div>

          {/* LOADING */}

          {loading ? (
            <div className="flex items-center justify-center gap-2 py-16 text-[11px] text-[var(--text-muted)]">
              <RefreshCw size={14} className="animate-spin" />
              Loading evaluations...
            </div>
          ) : error ? (
            <div className="py-16 text-center">
              <AlertCircle
                size={22}
                className="mx-auto mb-2 text-rose-400"
              />

              <p className="text-[11px] text-[var(--text-secondary)]">
                Unable to load evaluation history
              </p>

              <button
                type="button"
                onClick={loadEvaluations}
                className="mt-3 text-[10px] text-[var(--accent)] hover:underline"
              >
                Try again
              </button>
            </div>
          ) : evaluations.length === 0 ? (
            <div className="py-16 text-center">
              <ClipboardCheck
                size={24}
                className="mx-auto mb-3 text-[var(--text-muted)]"
              />

              <p className="text-[11px] font-medium text-[var(--text-primary)]">
                No evaluations found
              </p>

              <p className="mt-1 text-[10px] text-[var(--text-muted)]">
                Evaluations will appear here once investigations are evaluated.
              </p>
            </div>
          ) : (
            <>
              {/* SCROLLABLE TABLE */}

              <div className="max-h-[520px] overflow-auto">
                <table className="w-full min-w-[900px] border-collapse text-left">

                  {/* STICKY TABLE HEADER */}

                  <thead className="sticky top-0 z-10">
                    <tr className="border-b border-[var(--border)] bg-[var(--surface-raised)]">
                      {[
                        "Evaluation",
                        "Incident",
                        "Investigation",
                        "Type",
                        "Score",
                        "Status",
                        "Critical Issues",
                        "Evaluated At",
                      ].map((heading) => (
                        <th
                          key={heading}
                          className="whitespace-nowrap px-4 py-3 text-[9px] font-semibold uppercase tracking-wide text-[var(--text-muted)]"
                        >
                          {heading}
                        </th>
                      ))}
                    </tr>
                  </thead>

                  {/* TABLE BODY */}

                  <tbody>
                    {evaluations.map((evaluation) => (
                      <tr
                        key={evaluation.evaluation_id}
                        className="border-b border-[var(--border)] last:border-0 transition hover:bg-[var(--surface-raised)]"
                      >
                        {/* CLICKABLE EVALUATION ID */}

                        <td className="px-4 py-3">
                        <Link
                            href={`/evaluations/${evaluation.evaluation_id}`}
                            title={`View evaluation ${evaluation.evaluation_id}`}
                            className="inline-flex items-center rounded-md px-2 py-1 -ml-2 text-[11px] font-semibold text-[var(--accent)] transition-colors hover:bg-[var(--accent)]/10 hover:text-blue-300"
                        >
                            #{evaluation.evaluation_id}
                        </Link>
                        </td>

                        <td className="px-4 py-3 text-[10px] text-[var(--text-secondary)]">
                          #{evaluation.incident_id}
                        </td>

                        <td className="px-4 py-3 text-[10px] text-[var(--text-secondary)]">
                          #{evaluation.investigation_id}
                        </td>

                        <td className="px-4 py-3">
                          <span
                            className={`rounded border px-2 py-1 text-[9px] capitalize ${getTypeStyle(
                              evaluation.evaluation_type
                            )}`}
                          >
                            {evaluation.evaluation_type}
                          </span>
                        </td>

                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            <span
                              className={`text-[11px] font-semibold tabular-nums ${getScoreColor(
                                evaluation.percentage
                              )}`}
                            >
                              {evaluation.percentage.toFixed(1)}%
                            </span>

                            <span className="text-[9px] text-[var(--text-muted)]">
                              ({evaluation.total_score}/
                              {evaluation.maximum_score})
                            </span>
                          </div>
                        </td>

                        <td className="px-4 py-3">
                          <span
                            className={`whitespace-nowrap rounded border px-2 py-1 text-[9px] ${getStatusStyle(
                              evaluation.evaluation_status
                            )}`}
                          >
                            {evaluation.evaluation_status ===
                            "requires_review"
                              ? "Requires Review"
                              : "Completed"}
                          </span>
                        </td>

                        <td className="px-4 py-3">
                          {evaluation.has_critical_issues ? (
                            <span className="flex items-center gap-1 text-[10px] text-rose-400">
                              <AlertTriangle size={11} />
                              Yes
                            </span>
                          ) : (
                            <span className="text-[10px] text-[var(--text-muted)]">
                              No
                            </span>
                          )}
                        </td>

                        <td className="whitespace-nowrap px-4 py-3">
                          <span className="flex items-center gap-1.5 text-[9px] text-[var(--text-muted)]">
                            <Clock size={11} />
                            {formatDate(evaluation.evaluated_at)}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* TABLE FOOTER */}

              <div className="flex items-center justify-between border-t border-[var(--border)] px-4 py-2.5">
                <p className="text-[9px] text-[var(--text-muted)]">
                  Showing all {evaluations.length} evaluation records
                </p>

                {evaluations.length > 10 && (
                  <p className="flex items-center gap-1.5 text-[9px] text-[var(--text-muted)]">
                    <Clock size={11} />
                    Scroll to view older records
                  </p>
                )}
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}

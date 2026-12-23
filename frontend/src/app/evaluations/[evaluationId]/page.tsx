
"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  ArrowUpRight,
  AlertCircle,
  RefreshCw,
  AlertTriangle,
  ClipboardCheck,
  ShieldCheck,
  Target,
  FileSearch,
  Activity,
} from "lucide-react";

import {
  getEvaluationById,
  type Evaluation,
} from "@/lib/api";

// --------------------------------------------------
// DIMENSION CONFIGURATION
// --------------------------------------------------

const DIMENSIONS = [
  {
    key: "evidence_traceability",
    label: "Evidence Traceability",
    description: "Whether conclusions are linked to identifiable evidence.",
  },
  {
    key: "technical_accuracy",
    label: "Technical Accuracy",
    description: "Whether the technical explanation correctly identifies the failure.",
  },
  {
    key: "evidence_consistency",
    label: "Evidence Consistency",
    description: "Whether the investigation remains consistent with available evidence.",
  },
  {
    key: "impact_accuracy",
    label: "Impact Accuracy",
    description: "Whether the stated impact is supported by evidence.",
  },
  {
    key: "resolution_quality",
    label: "Resolution Quality",
    description: "Whether the proposed resolution is technically appropriate.",
  },
  {
    key: "uncertainty_handling",
    label: "Uncertainty Handling",
    description: "Whether limitations and unknowns are communicated appropriately.",
  },
] as const;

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

function getScoreColor(score: number) {
  if (score >= 80) return "text-emerald-400";
  if (score >= 60) return "text-amber-400";
  return "text-rose-400";
}

function getSeverityStyle(severity: string) {
  switch (severity.toLowerCase()) {
    case "critical":
      return "border-rose-500/20 bg-rose-500/10 text-rose-400";
    case "high":
      return "border-orange-500/20 bg-orange-500/10 text-orange-400";
    case "medium":
      return "border-amber-500/20 bg-amber-500/10 text-amber-400";
    case "low":
      return "border-blue-500/20 bg-blue-500/10 text-blue-400";
    default:
      return "border-[var(--border)] bg-[var(--surface-raised)] text-[var(--text-secondary)]";
  }
}

function getStatusStyle(status: Evaluation["evaluation_status"]) {
  return status === "completed"
    ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
    : "border-amber-500/20 bg-amber-500/10 text-amber-400";
}

function getDimensionColor(score: number) {
  if (score === 3) return "bg-emerald-400";
  if (score === 2) return "bg-blue-400";
  if (score === 1) return "bg-amber-400";
  return "bg-rose-400";
}

// --------------------------------------------------
// SCORE CARD
// --------------------------------------------------

function ScoreCard({
  label,
  value,
  description,
  icon: Icon,
}: {
  label: string;
  value: string | number;
  description: string;
  icon: typeof ClipboardCheck;
}) {
  return (
    <div className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-4">
      <div className="flex items-center justify-between">
        <p className="text-[10px] text-[var(--text-muted)]">{label}</p>
        <Icon size={15} className="text-[var(--accent)]" />
      </div>

      <p className="mt-3 text-[23px] font-semibold text-[var(--text-primary)]">
        {value}
      </p>

      <p className="mt-1 text-[9px] text-[var(--text-muted)]">
        {description}
      </p>
    </div>
  );
}

// --------------------------------------------------
// EVALUATION DETAIL PAGE
// --------------------------------------------------

export default function EvaluationDetailPage() {
  const params = useParams<{ evaluationId: string }>();
  const evaluationId = Number(params.evaluationId);

  const [evaluation, setEvaluation] = useState<Evaluation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // --------------------------------------------------
  // LOAD EVALUATION
  // --------------------------------------------------

  const loadEvaluation = useCallback(async () => {
    if (!Number.isInteger(evaluationId) || evaluationId <= 0) {
      setError("Invalid evaluation ID.");
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result = await getEvaluationById(evaluationId);
      setEvaluation(result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load evaluation details."
      );
      setEvaluation(null);
    } finally {
      setLoading(false);
    }
  }, [evaluationId]);

  useEffect(() => {
    void loadEvaluation();
  }, [loadEvaluation]);

  // --------------------------------------------------
  // LOADING STATE
  // --------------------------------------------------

  if (loading) {
    return (
      <div className="flex h-[calc(100vh-var(--header-height))] items-center justify-center bg-[var(--background)]">
        <div className="flex items-center gap-2 text-[11px] text-[var(--text-muted)]">
          <RefreshCw size={15} className="animate-spin" />
          Loading evaluation details...
        </div>
      </div>
    );
  }

  // --------------------------------------------------
  // ERROR STATE
  // --------------------------------------------------

  if (error || !evaluation) {
    return (
      <div className="flex h-[calc(100vh-var(--header-height))] flex-col items-center justify-center bg-[var(--background)]">
        <AlertCircle size={28} className="mb-3 text-rose-400" />

        <p className="text-[12px] font-semibold text-[var(--text-primary)]">
          Unable to load evaluation
        </p>

        <p className="mt-2 max-w-md text-center text-[10px] text-[var(--text-muted)]">
          {error || "The requested evaluation could not be found."}
        </p>

        <div className="mt-5 flex gap-3">
          <button
            type="button"
            onClick={loadEvaluation}
            className="flex items-center gap-2 rounded-md border border-[var(--border)] px-3 py-2 text-[10px] text-[var(--text-secondary)] hover:bg-[var(--surface-raised)]"
          >
            <RefreshCw size={12} />
            Retry
          </button>

          <Link
            href="/evaluations"
            className="rounded-md bg-[var(--accent)] px-3 py-2 text-[10px] font-medium text-white"
          >
            Back to Evaluations
          </Link>
        </div>
      </div>
    );
  }

  // --------------------------------------------------
  // DERIVED VALUES
  // --------------------------------------------------

  const percentage = evaluation.percentage;
  const detectedIssues = evaluation.detected_issues ?? [];

  // --------------------------------------------------
  // PAGE
  // --------------------------------------------------

  return (
    <div className="flex h-[calc(100vh-var(--header-height))] min-h-0 flex-col overflow-hidden bg-[var(--background)]">

      {/* HEADER */}

      <div className="flex shrink-0 items-center justify-between border-b border-[var(--border)] px-6 py-4">
        <div className="flex items-center gap-3">
          <Link
            href="/evaluations"
            className="rounded-md border border-[var(--border)] p-2 text-[var(--text-secondary)] transition hover:bg-[var(--surface-raised)]"
            title="Back to evaluations"
          >
            <ArrowLeft size={14} />
          </Link>

          <div>
            <h1 className="text-[15px] font-semibold text-[var(--text-primary)]">
              Evaluation #{evaluation.evaluation_id}
            </h1>

            <p className="mt-1 text-[10px] text-[var(--text-muted)]">
              Investigation quality assessment
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">

          {/* OPEN ASSOCIATED INCIDENT */}

          <Link
            href={`/incidents?incidentId=${evaluation.incident_id}`}
            title={`Open Incident #${evaluation.incident_id} workspace`}
            className="inline-flex items-center gap-2 rounded-md border border-[var(--border)] bg-[var(--surface)] px-3 py-2 text-[10px] font-medium text-[var(--accent)] transition hover:border-[var(--accent)]/40 hover:bg-[var(--accent)]/10"
          >
            <FileSearch size={13} />
            <span>View Incident #{evaluation.incident_id}</span>
            <ArrowUpRight size={12} />
          </Link>

          <span
            className={`rounded border px-3 py-1.5 text-[9px] font-medium ${getStatusStyle(
              evaluation.evaluation_status
            )}`}
          >
            {evaluation.evaluation_status === "completed"
              ? "Completed"
              : "Requires Review"}
          </span>
        </div>
      </div>

      {/* CONTENT */}

      <div className="min-h-0 flex-1 space-y-5 overflow-y-auto p-6">

        {/* OVERVIEW */}

        <section>
          <div className="mb-3">
            <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
              Evaluation Overview
            </h2>
            <p className="mt-1 text-[9px] text-[var(--text-muted)]">
              Overall investigation quality and evaluation metadata
            </p>
          </div>

          <div className="grid grid-cols-4 gap-3">
            <ScoreCard
              label="Overall Score"
              value={`${percentage.toFixed(1)}%`}
              description={`${evaluation.total_score} out of ${evaluation.maximum_score} points`}
              icon={Target}
            />

            <ScoreCard
              label="Investigation"
              value={`#${evaluation.investigation_id}`}
              description="Associated investigation"
              icon={FileSearch}
            />

            <ScoreCard
              label="Incident"
              value={`#${evaluation.incident_id}`}
              description="Associated incident"
              icon={Activity}
            />

            <ScoreCard
              label="Detected Issues"
              value={detectedIssues.length}
              description={
                evaluation.has_critical_issues
                  ? "Critical issues detected"
                  : "Total detected quality issues"
              }
              icon={AlertTriangle}
            />
          </div>
        </section>

        {/* OVERALL SCORE */}

        <section className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-5">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
                Overall Evaluation Score
              </h2>

              <p className="mt-1 text-[9px] text-[var(--text-muted)]">
                Combined score across all six evaluation dimensions
              </p>
            </div>

            <span className={`text-[21px] font-semibold tabular-nums ${getScoreColor(percentage)}`}>
              {percentage.toFixed(1)}%
            </span>
          </div>

          <div className="mt-4 h-2 overflow-hidden rounded-full bg-[var(--surface-raised)]">
            <div
              className={`h-full rounded-full transition-all ${
                percentage >= 80
                  ? "bg-emerald-400"
                  : percentage >= 60
                    ? "bg-amber-400"
                    : "bg-rose-400"
              }`}
              style={{
                width: `${Math.min(100, Math.max(0, percentage))}%`,
              }}
            />
          </div>

          <div className="mt-2 flex justify-between text-[9px] text-[var(--text-muted)]">
            <span>0%</span>
            <span>
              {evaluation.total_score} / {evaluation.maximum_score} points
            </span>
            <span>100%</span>
          </div>
        </section>

        {/* DIMENSION SCORES */}

        <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
          <div className="border-b border-[var(--border)] px-4 py-3">
            <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
              Evaluation Dimensions
            </h2>

            <p className="mt-1 text-[9px] text-[var(--text-muted)]">
              Individual rubric scores across six quality dimensions
            </p>
          </div>

          <div className="divide-y divide-[var(--border)]">
            {DIMENSIONS.map((dimension) => {
              const score =
                evaluation.dimension_scores[dimension.key] ?? 0;

              return (
                <div
                  key={dimension.key}
                  className="flex items-center justify-between gap-5 px-4 py-4"
                >
                  <div className="min-w-0 flex-1">
                    <p className="text-[10px] font-medium text-[var(--text-primary)]">
                      {dimension.label}
                    </p>

                    <p className="mt-1 text-[9px] text-[var(--text-muted)]">
                      {dimension.description}
                    </p>

                    <div className="mt-3 flex gap-1.5">
                      {[0, 1, 2].map((index) => (
                        <div
                          key={index}
                          className={`h-1.5 flex-1 rounded-full ${
                            index < score
                              ? getDimensionColor(score)
                              : "bg-[var(--surface-raised)]"
                          }`}
                        />
                      ))}
                    </div>
                  </div>

                  <div className="w-16 shrink-0 text-right">
                    <span className="text-[15px] font-semibold tabular-nums text-[var(--text-primary)]">
                      {score}
                    </span>

                    <span className="text-[10px] text-[var(--text-muted)]">
                      {" "}/ 3
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* DETECTED ISSUES */}

        <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
          <div className="flex items-center justify-between border-b border-[var(--border)] px-4 py-3">
            <div>
              <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
                Detected Issues
              </h2>

              <p className="mt-1 text-[9px] text-[var(--text-muted)]">
                Quality issues identified during evaluation
              </p>
            </div>

            <span className="rounded-md border border-[var(--border)] px-2 py-1 text-[9px] text-[var(--text-muted)]">
              {detectedIssues.length} issues
            </span>
          </div>

          {detectedIssues.length === 0 ? (
            <div className="flex flex-col items-center py-10">
              <ShieldCheck
                size={25}
                className="mb-2 text-emerald-400"
              />

              <p className="text-[11px] font-medium text-[var(--text-primary)]">
                No issues detected
              </p>

              <p className="mt-1 text-[9px] text-[var(--text-muted)]">
                No quality issues were identified in this evaluation.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-[var(--border)]">
              {detectedIssues.map((issue, index) => (
                <div
                  key={`${issue.code}-${index}`}
                  className="space-y-2 px-4 py-4"
                >
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-[10px] font-semibold text-[var(--text-primary)]">
                      {issue.name}
                    </span>

                    <span
                      className={`rounded border px-2 py-0.5 text-[8px] uppercase ${getSeverityStyle(
                        issue.severity
                      )}`}
                    >
                      {issue.severity}
                    </span>
                  </div>

                  <p className="text-[9px] text-[var(--text-secondary)]">
                    {issue.description}
                  </p>

                  <div className="flex flex-wrap gap-3 text-[9px] text-[var(--text-muted)]">
                    <span>Code: {issue.code}</span>
                    <span>Dimension: {issue.dimension}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* EVALUATION METADATA */}

        <section className="rounded-lg border border-[var(--border)] bg-[var(--surface)]">
          <div className="border-b border-[var(--border)] px-4 py-3">
            <h2 className="text-[11px] font-semibold text-[var(--text-primary)]">
              Evaluation Metadata
            </h2>
          </div>

          <div className="grid grid-cols-3 gap-4 p-4">
            <div>
              <p className="text-[9px] text-[var(--text-muted)]">
                Evaluation Type
              </p>
              <p className="mt-1 text-[10px] capitalize text-[var(--text-primary)]">
                {evaluation.evaluation_type}
              </p>
            </div>

            <div>
              <p className="text-[9px] text-[var(--text-muted)]">
                Rubric Version
              </p>
              <p className="mt-1 text-[10px] text-[var(--text-primary)]">
                {evaluation.rubric_version}
              </p>
            </div>

            <div>
              <p className="text-[9px] text-[var(--text-muted)]">
                Issue Catalog Version
              </p>
              <p className="mt-1 text-[10px] text-[var(--text-primary)]">
                {evaluation.issue_catalog_version}
              </p>
            </div>

            <div>
              <p className="text-[9px] text-[var(--text-muted)]">
                Evaluation ID
              </p>
              <p className="mt-1 text-[10px] text-[var(--text-primary)]">
                #{evaluation.evaluation_id}
              </p>
            </div>

            <div>
              <p className="text-[9px] text-[var(--text-muted)]">
                Evaluation Status
              </p>
              <p className="mt-1 text-[10px] capitalize text-[var(--text-primary)]">
                {evaluation.evaluation_status.replace("_", " ")}
              </p>
            </div>

            <div>
              <p className="text-[9px] text-[var(--text-muted)]">
                Evaluated At
              </p>
              <p className="mt-1 text-[10px] text-[var(--text-primary)]">
                {formatDate(evaluation.evaluated_at)}
              </p>
            </div>
          </div>
        </section>

        {/* FOOTER */}

        <div className="flex items-center justify-between pb-2">
          <p className="text-[9px] text-[var(--text-muted)]">
            RootIQ Investigation Evaluation
          </p>

          <Link
            href="/evaluations"
            className="flex items-center gap-1.5 text-[10px] text-[var(--accent)] hover:underline"
          >
            <ArrowLeft size={12} />
            Back to Evaluation History
          </Link>
        </div>
      </div>
    </div>
  );
}

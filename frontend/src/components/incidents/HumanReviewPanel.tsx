
"use client";

import { useState } from "react";
import {
  CheckCircle2,
  XCircle,
  Loader2,
  ClipboardCheck,
  Clock3,
  UserRound,
} from "lucide-react";

import {
  createHumanReview,
  type Incident,
  type Investigation,
  type HumanReview,
} from "@/lib/api";

interface HumanReviewPanelProps {
  incident: Incident;
  investigation: Investigation | null;
  humanReviews: HumanReview[];
  onReviewSubmitted: (review: HumanReview) => void;
}

export default function HumanReviewPanel({
  incident,
  investigation,
  humanReviews,
  onReviewSubmitted,
}: HumanReviewPanelProps) {
  const [reviewerIdentifier, setReviewerIdentifier] = useState("");
  const [feedback, setFeedback] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const latestReview = [...humanReviews].sort(
    (a, b) =>
      new Date(b.reviewed_at).getTime() -
      new Date(a.reviewed_at).getTime()
  )[0];

  async function submitReview(
    decision: "accepted" | "rejected"
  ) {
    if (!investigation) {
      setError("An investigation is required before submitting a review.");
      return;
    }

    if (!reviewerIdentifier.trim()) {
      setError("Please enter the reviewer identifier.");
      return;
    }

    setSubmitting(true);
    setError("");

    try {
      const review = await createHumanReview({
        incident_id: incident.id,
        investigation_id: investigation.id,
        reviewer_identifier: reviewerIdentifier.trim(),
        decision,
        feedback: feedback.trim() || null,
      });

      onReviewSubmitted(review);
      setFeedback("");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to submit the review."
      );
    } finally {
      setSubmitting(false);
    }
  }

  const decisionLabel = (decision: HumanReview["decision"]) => {
    switch (decision) {
      case "accepted":
        return "Approved";
      case "rejected":
        return "Rejected";
      case "needs_changes":
        return "Changes requested";
      default:
        return decision;
    }
  };

  const decisionStyles = (decision: HumanReview["decision"]) => {
    switch (decision) {
      case "accepted":
        return {
          badge: "border-emerald-500/30 bg-emerald-500/10 text-emerald-400",
          icon: "text-emerald-400",
        };
      case "rejected":
        return {
          badge: "border-rose-500/30 bg-rose-500/10 text-rose-400",
          icon: "text-rose-400",
        };
      default:
        return {
          badge: "border-amber-500/30 bg-amber-500/10 text-amber-400",
          icon: "text-amber-400",
        };
    }
  };

  const formatReviewDate = (value: string) => {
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
  };

  return (
    <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
      {/* SECTION HEADER */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border)] px-4 py-3">
        <div className="flex items-center gap-2">
          <ClipboardCheck size={16} className="text-[var(--accent)]" />

          <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
            Human Review
          </h3>
        </div>

        {latestReview && (
          <span
            className={`rounded-md border px-2.5 py-1 text-[10px] font-medium ${
              decisionStyles(latestReview.decision).badge
            }`}
          >
            {decisionLabel(latestReview.decision)}
          </span>
        )}

        {!latestReview && (
          <span className="rounded-md border border-amber-500/30 bg-amber-500/10 px-2.5 py-1 text-[10px] font-medium text-amber-400">
            Pending Review
          </span>
        )}
      </div>

      {/* COMPLETED REVIEW */}
      {latestReview ? (
        <div className="px-4 py-4">
          <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
            <div className="flex items-center gap-2 text-[10px] text-[var(--text-secondary)]">
              <UserRound size={13} className="text-[var(--text-muted)]" />

              <span>
                Reviewer:{" "}
                <span className="font-medium text-[var(--text-primary)]">
                  {latestReview.reviewer_identifier}
                </span>
              </span>
            </div>

            <div className="flex items-center gap-2 text-[10px] text-[var(--text-muted)]">
              <Clock3 size={13} />

              {formatReviewDate(latestReview.reviewed_at)}
            </div>
          </div>

          {latestReview.feedback ? (
            <div className="mt-3 rounded-md border border-[var(--border)] bg-[var(--surface-raised)] px-3 py-2.5">
              <p className="mb-1 text-[9px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                Review Feedback
              </p>

              <p className="whitespace-pre-wrap text-[11px] leading-relaxed text-[var(--text-secondary)]">
                {latestReview.feedback}
              </p>
            </div>
          ) : (
            <p className="mt-3 text-[10px] text-[var(--text-muted)]">
              No additional review feedback provided.
            </p>
          )}

          <p className="mt-3 text-[10px] text-[var(--text-muted)]">
            This investigation has already been reviewed. The review decision
            is recorded in the review history.
          </p>
        </div>
      ) : (
        /* PENDING REVIEW FORM */
        <>
          <div className="grid gap-3 px-4 py-4 lg:grid-cols-[1fr_1.5fr_auto]">
            <div>
              <label className="mb-1.5 block text-[10px] font-medium text-[var(--text-secondary)]">
                Reviewer Identifier
              </label>

              <input
                type="text"
                value={reviewerIdentifier}
                onChange={(event) =>
                  setReviewerIdentifier(event.target.value)
                }
                placeholder="Enter reviewer ID"
                disabled={submitting}
                className="w-full rounded-md border border-[var(--border)] bg-[var(--surface-raised)] px-3 py-2 text-[11px] text-[var(--text-primary)] outline-none placeholder:text-[var(--text-muted)] focus:border-[var(--accent)] disabled:opacity-50"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-[10px] font-medium text-[var(--text-secondary)]">
                Review Feedback
              </label>

              <textarea
                value={feedback}
                onChange={(event) => setFeedback(event.target.value)}
                placeholder="Add comments or reasoning (optional)"
                rows={1}
                disabled={submitting}
                className="w-full resize-none rounded-md border border-[var(--border)] bg-[var(--surface-raised)] px-3 py-2 text-[11px] text-[var(--text-primary)] outline-none placeholder:text-[var(--text-muted)] focus:border-[var(--accent)] disabled:opacity-50"
              />
            </div>

            <div className="flex items-end gap-2">
              <button
                type="button"
                onClick={() => submitReview("accepted")}
                disabled={submitting || !investigation}
                className="flex items-center justify-center gap-1.5 rounded-md bg-emerald-600 px-3 py-2 text-[11px] font-medium text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-40"
              >
                {submitting ? (
                  <Loader2 size={13} className="animate-spin" />
                ) : (
                  <CheckCircle2 size={13} />
                )}
                Approve
              </button>

              <button
                type="button"
                onClick={() => submitReview("rejected")}
                disabled={submitting || !investigation}
                className="flex items-center justify-center gap-1.5 rounded-md border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-[11px] font-medium text-rose-400 transition hover:bg-rose-500/20 disabled:cursor-not-allowed disabled:opacity-40"
              >
                <XCircle size={13} />
                Reject
              </button>
            </div>
          </div>

          {error && (
            <p className="px-4 pb-3 text-[10px] text-rose-400">
              {error}
            </p>
          )}

          {!investigation && (
            <p className="px-4 pb-3 text-[10px] text-amber-400">
              Review actions are unavailable because no investigation exists
              for this incident.
            </p>
          )}
        </>
      )}
    </section>
  );
}

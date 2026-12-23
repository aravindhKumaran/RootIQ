
"use client";

import { Terminal, ExternalLink, AlertCircle } from "lucide-react";
import type { JobRun } from "@/lib/api";

interface FailureOutputProps {
  jobRun: JobRun | null;
}

function formatRawEvent(event: Record<string, unknown>): string {
  return JSON.stringify(event, null, 2);
}

export default function FailureOutput({ jobRun }: FailureOutputProps) {
  if (!jobRun) {
    return (
      <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
        <div className="flex items-center gap-2 border-b border-[var(--border)] px-4 py-3">
          <Terminal size={14} className="text-[var(--text-secondary)]" />
          <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
            Failure Output
          </h3>
        </div>

        <div className="px-4 py-8 text-center text-[11px] text-[var(--text-muted)]">
          Associated job run information is unavailable.
        </div>
      </section>
    );
  }

  const rawEvent = jobRun.raw_event
    ? formatRawEvent(jobRun.raw_event)
    : null;

  return (
    <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
      <div className="flex items-center justify-between border-b border-[var(--border)] px-4 py-3">
        <div className="flex items-center gap-2">
          <Terminal size={14} className="text-[var(--text-secondary)]" />
          <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
            Failure Output
          </h3>
        </div>

        <div className="flex items-center gap-2">
          <span className="rounded border border-rose-500/20 bg-rose-500/10 px-2 py-1 text-[9px] font-semibold uppercase text-rose-400">
            {jobRun.run_status}
          </span>

          {jobRun.run_url && (
            <a
              href={jobRun.run_url}
              target="_blank"
              rel="noreferrer"
              title="Open external job run"
              className="text-[var(--text-muted)] transition hover:text-[var(--accent)]"
            >
              <ExternalLink size={13} />
            </a>
          )}
        </div>
      </div>

      <div className="bg-[#080D14] px-4 py-4">
        {jobRun.error_message ? (
          <div className="flex gap-2">
            <AlertCircle
              size={14}
              className="mt-0.5 shrink-0 text-rose-400"
            />

            <pre className="whitespace-pre-wrap break-words font-mono text-[11px] leading-[1.8] text-rose-300">
              {jobRun.error_message}
            </pre>
          </div>
        ) : (
          <p className="font-mono text-[11px] text-[var(--text-muted)]">
            No error message was supplied by the backend.
          </p>
        )}

        {rawEvent && (
          <details className="mt-4 border-t border-white/10 pt-3">
            <summary className="cursor-pointer text-[10px] font-medium text-[var(--text-secondary)] hover:text-white">
              View raw execution event
            </summary>

            <pre className="mt-3 max-h-[280px] overflow-auto whitespace-pre-wrap break-words font-mono text-[10px] leading-relaxed text-slate-400">
              {rawEvent}
            </pre>
          </details>
        )}
      </div>
    </section>
  );
}

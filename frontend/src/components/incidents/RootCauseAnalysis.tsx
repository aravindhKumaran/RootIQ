"use client";

import { useState } from "react";

import {
  BrainCircuit,
  Check,
  CheckCircle2,
  Clock3,
  AlertCircle,
  ChevronDown,
  ChevronRight,
  ClipboardList,
  Copy,
  FileCode2,
  ShieldAlert,
  Search,
  Code2,
  Info,
} from "lucide-react";

import type { Investigation } from "@/lib/api";

interface RootCauseAnalysisProps {
  investigation: Investigation | null;
}

type JsonRecord = Record<string, unknown>;

interface IncidentSummary {
  title?: string;
  summary?: string;
  narrative?: string;
  failure_stage?: string;
  impact_assessment?: string;
}

interface Finding {
  summary?: string;
  fact?: string;
  evidence_reference?: string;
  significance?: string;
}

interface RootCause {
  summary?: string;
  explanation?: string;
  supporting_evidence?: string[];
  confidence?: string;
  verification_steps?: string[];
}

interface AlternativeHypothesis {
  summary?: string;
  title?: string;
  explanation?: string;
  supporting_evidence?: string[];
  confidence?: string;
  verification_steps?: string[];
}

interface ResolutionAction {
  summary?: string;
  step?: number;
  title?: string;
  instructions?: string[];
  expected_outcome?: string;
  risk?: string;
  validation_steps?: string[];
}

interface RecommendedResolution {
  summary?: string;
  narrative?: string;
  actions?: ResolutionAction[];
}

interface ProposedCodeChange {
  file_path?: string;
  explanation?: string;
  proposed_change?: string;
}

interface CodeAnalysis {
  summary?: string;
  status?: string;
  affected_files?: string[];
  proposed_changes?: ProposedCodeChange[];
}

interface InvestigationLimitations {
  summary?: string;
  available_information?: string[];
  missing_information?: string[];
  uncertainties?: string[];
}

interface InvestigationResult {
  incident_summary?: IncidentSummary;
  findings?: Finding[];
  root_cause?: RootCause;
  alternative_hypotheses?: AlternativeHypothesis[];
  recommended_resolution?: RecommendedResolution;
  code_analysis?: CodeAnalysis;
  limitations?: InvestigationLimitations;
}

function isRecord(value: unknown): value is JsonRecord {
  return (
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value)
  );
}

function asRecord<T>(value: unknown): T | null {
  return isRecord(value) ? (value as T) : null;
}

function asString(value: unknown): string {
  return typeof value === "string" ? value : "";
}

function asStringArray(value: unknown): string[] {
  if (!Array.isArray(value)) return [];

  return value.filter(
    (item): item is string => typeof item === "string"
  );
}

function formatLabel(value: string): string {
  return value
    .replace(/_/g, " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function Section({
  title,
  icon: Icon,
  children,
}: {
  title: string;
  icon: React.ElementType;
  children: React.ReactNode;
}) {
  return (
    <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
      <div className="flex items-center gap-2 border-b border-[var(--border)] px-4 py-3">
        <Icon size={14} className="text-[var(--accent)]" />

        <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
          {title}
        </h3>
      </div>

      <div className="p-4">{children}</div>
    </section>
  );
}

function SummaryText({
  children,
}: {
  children?: string;
}) {
  if (!children) return null;

  return (
    <p className="whitespace-pre-wrap text-[11px] leading-[1.8] text-[var(--text-primary)]">
      {children}
    </p>
  );
}

function DetailText({
  label,
  value,
}: {
  label: string;
  value?: string;
}) {
  if (!value) return null;

  return (
    <div>
      <p className="mb-1 text-[9px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
        {label}
      </p>

      <p className="whitespace-pre-wrap break-words text-[11px] leading-[1.8] text-[var(--text-secondary)]">
        {value}
      </p>
    </div>
  );
}

function StringList({
  title,
  items,
}: {
  title: string;
  items?: string[];
}) {
  if (!items?.length) return null;

  return (
    <div>
      <p className="mb-2 text-[9px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
        {title}
      </p>

      <ul className="space-y-2">
        {items.map((item, index) => (
          <li
            key={`${title}-${index}`}
            className="flex items-start gap-2 text-[11px] leading-[1.7] text-[var(--text-secondary)]"
          >
            <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-[var(--accent)]" />
            <span className="break-words">{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ConfidenceBadge({
  value,
}: {
  value?: string;
}) {
  if (!value) return null;

  const confidence = value.toLowerCase();

  const styles: Record<string, string> = {
    high: "border-emerald-500/20 bg-emerald-500/10 text-emerald-400",
    medium: "border-amber-500/20 bg-amber-500/10 text-amber-400",
    low: "border-rose-500/20 bg-rose-500/10 text-rose-400",
  };

  return (
    <span
      className={`rounded-md border px-2 py-1 text-[9px] font-semibold uppercase ${
        styles[confidence] ??
        "border-[var(--border)] text-[var(--text-secondary)]"
      }`}
    >
      {formatLabel(value)} confidence
    </span>
  );
}

function Expandable({
  title,
  children,
}: {
  title: string;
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
      </button>

      {open && (
        <div className="border-t border-[var(--border)] p-4">
          {children}
        </div>
      )}
    </section>
  );
}

function CopyButton({
  value,
  label,
}: {
  value: string;
  label: string;
}) {
  const [copied, setCopied] = useState(false);

  async function handleCopy() {
    if (!value.trim()) return;

    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);

      window.setTimeout(() => {
        setCopied(false);
      }, 1500);
    } catch {
      setCopied(false);
    }
  }

  return (
    <button
      type="button"
      onClick={handleCopy}
      disabled={!value.trim()}
      title={copied ? "Copied" : label}
      aria-label={copied ? "Copied to clipboard" : label}
      className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-md border border-[var(--border)] text-[var(--text-muted)] transition hover:border-[var(--accent)] hover:text-[var(--accent)] disabled:cursor-not-allowed disabled:opacity-40"
    >
      {copied ? (
        <Check size={13} className="text-emerald-400" />
      ) : (
        <Copy size={13} />
      )}
    </button>
  );
}

function EmptyState({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <p className="rounded-md border border-dashed border-[var(--border)] px-3 py-4 text-center text-[10px] leading-relaxed text-[var(--text-muted)]">
      {children}
    </p>
  );
}

function buildResolutionCopyText(action: ResolutionAction): string {
  return [
    action.step !== undefined
      ? `Step ${action.step}: ${action.title || "Recommended action"}`
      : action.title || "Recommended action",
    action.summary ? `\n${action.summary}` : "",
    action.instructions?.length
      ? `\n\nInstructions:\n${action.instructions.map((item) => `- ${item}`).join("\n")}`
      : "",
    action.expected_outcome
      ? `\n\nExpected outcome:\n${action.expected_outcome}`
      : "",
    action.validation_steps?.length
      ? `\n\nValidation steps:\n${action.validation_steps.map((item) => `- ${item}`).join("\n")}`
      : "",
  ].join("");
}

export default function RootCauseAnalysis({
  investigation,
}: RootCauseAnalysisProps) {
  if (!investigation) {
    return (
      <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
        <div className="flex items-center gap-2 border-b border-[var(--border)] px-4 py-3">
          <BrainCircuit size={14} className="text-violet-400" />

          <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
            AI Investigation
          </h3>
        </div>

        <div className="px-4 py-8 text-center text-[11px] text-[var(--text-muted)]">
          No AI investigation is available for this incident.
        </div>
      </section>
    );
  }

  const result = investigation.result;
  const status = investigation.investigation_status.toLowerCase();

  const isCompleted = status === "completed";
  const isFailed = status === "failed" || status === "error";

  const parsed = result
    ? asRecord<InvestigationResult>(result)
    : null;

  const incidentSummary = asRecord<IncidentSummary>(
    parsed?.incident_summary
  );

  const findings = Array.isArray(parsed?.findings)
    ? parsed.findings
        .map((item) => asRecord<Finding>(item))
        .filter((item): item is Finding => item !== null)
    : [];

  const rootCause = asRecord<RootCause>(parsed?.root_cause);

  const alternatives = Array.isArray(parsed?.alternative_hypotheses)
    ? parsed.alternative_hypotheses
        .map((item) => asRecord<AlternativeHypothesis>(item))
        .filter(
          (item): item is AlternativeHypothesis => item !== null
        )
    : [];

  const resolution = asRecord<RecommendedResolution>(
    parsed?.recommended_resolution
  );

  const actions = Array.isArray(resolution?.actions)
    ? resolution.actions
        .map((item) => asRecord<ResolutionAction>(item))
        .filter(
          (item): item is ResolutionAction => item !== null
        )
    : [];

  const codeAnalysis = asRecord<CodeAnalysis>(
    parsed?.code_analysis
  );

  const proposedChanges = Array.isArray(
    codeAnalysis?.proposed_changes
  )
    ? codeAnalysis.proposed_changes
        .map((item) => asRecord<ProposedCodeChange>(item))
        .filter(
          (item): item is ProposedCodeChange => item !== null
        )
    : [];

  const limitations = asRecord<InvestigationLimitations>(
    parsed?.limitations
  );

  const availableInformation = asStringArray(
    limitations?.available_information
  );

  const missingInformation = asStringArray(
    limitations?.missing_information
  );

  const uncertainties = asStringArray(
    limitations?.uncertainties
  );

  const affectedFiles = asStringArray(
    codeAnalysis?.affected_files
  );

  const codeStatus = asString(codeAnalysis?.status);
  const hasStructuredResult = parsed !== null;

  return (
    <div className="space-y-4">
      {/* INVESTIGATION HEADER */}
      <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border)] px-4 py-3">
          <div className="flex items-center gap-2">
            <BrainCircuit size={14} className="text-violet-400" />

            <h3 className="text-[11px] font-semibold text-[var(--text-primary)]">
              AI Investigation
            </h3>
          </div>

          <span
            className={`rounded-md border px-2 py-1 text-[9px] font-semibold uppercase ${
              isCompleted
                ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
                : isFailed
                  ? "border-rose-500/20 bg-rose-500/10 text-rose-400"
                  : "border-amber-500/20 bg-amber-500/10 text-amber-400"
            }`}
          >
            {formatLabel(investigation.investigation_status)}
          </span>
        </div>

        <div className="flex flex-wrap gap-x-6 gap-y-3 p-4">
          <div>
            <p className="text-[9px] uppercase tracking-wider text-[var(--text-muted)]">
              Provider
            </p>
            <p className="mt-1 text-[11px] font-medium text-[var(--text-primary)]">
              {investigation.model_provider}
            </p>
          </div>

          <div>
            <p className="text-[9px] uppercase tracking-wider text-[var(--text-muted)]">
              Model
            </p>
            <p className="mt-1 text-[11px] font-medium text-[var(--text-primary)]">
              {investigation.model_name}
            </p>
          </div>

          <div>
            <p className="text-[9px] uppercase tracking-wider text-[var(--text-muted)]">
              Prompt Version
            </p>
            <p className="mt-1 text-[11px] font-medium text-[var(--text-primary)]">
              {investigation.prompt_version}
            </p>
          </div>

          <div>
            <p className="text-[9px] uppercase tracking-wider text-[var(--text-muted)]">
              Investigation ID
            </p>
            <p className="mt-1 text-[11px] font-medium text-[var(--text-primary)]">
              #{investigation.id}
            </p>
          </div>
        </div>

        {!hasStructuredResult && (
          <div className="border-t border-[var(--border)] px-4 py-4">
            <div className="flex items-start gap-2 text-[11px] text-[var(--text-muted)]">
              {isFailed ? (
                <AlertCircle size={14} className="mt-0.5 text-rose-400" />
              ) : (
                <Clock3 size={14} className="mt-0.5" />
              )}

              <span>
                {investigation.error_message ||
                  "No structured investigation result is available."}
              </span>
            </div>
          </div>
        )}

        {isCompleted && hasStructuredResult && (
          <div className="flex items-center gap-2 border-t border-[var(--border)] px-4 py-3 text-[10px] text-emerald-400">
            <CheckCircle2 size={13} />
            Investigation completed
          </div>
        )}
      </section>

      {!hasStructuredResult ? null : (
        <>
          {/* 1. INCIDENT SUMMARY */}
          {incidentSummary && (
            <Section title="Incident Summary" icon={Info}>
              {incidentSummary.title && (
                <h4 className="mb-2 text-[13px] font-semibold text-[var(--text-primary)]">
                  {incidentSummary.title}
                </h4>
              )}

              <SummaryText>{incidentSummary.summary}</SummaryText>

              <div className="mt-4 space-y-3">
                <DetailText
                  label="What happened"
                  value={incidentSummary.narrative}
                />

                <DetailText
                  label="Failure stage"
                  value={incidentSummary.failure_stage}
                />

                <DetailText
                  label="Impact assessment"
                  value={incidentSummary.impact_assessment}
                />
              </div>
            </Section>
          )}

          {/* 2. ROOT CAUSE ANALYSIS */}
          {rootCause && (
            <Section title="Root Cause Analysis" icon={Search}>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-[12px] font-semibold text-[var(--text-primary)]">
                  Identified Root Cause
                </p>

                <ConfidenceBadge value={rootCause.confidence} />
              </div>

              <div className="mt-3">
                <SummaryText>{rootCause.summary}</SummaryText>
              </div>

              <div className="mt-4">
                <DetailText
                  label="Detailed explanation"
                  value={rootCause.explanation}
                />
              </div>

              <div className="mt-4 space-y-4">
                <StringList
                  title="Supporting evidence"
                  items={rootCause.supporting_evidence}
                />

                <StringList
                  title="Verification steps"
                  items={rootCause.verification_steps}
                />
              </div>
            </Section>
          )}

          {/* 3. RECOMMENDED RESOLUTION */}
          <Section title="Recommended Resolution" icon={ClipboardList}>
            {resolution ? (
              <>
                <SummaryText>{resolution.summary}</SummaryText>

                <div className="mt-3">
                  <DetailText
                    label="Resolution overview"
                    value={resolution.narrative}
                  />
                </div>

                {actions.length > 0 && (
                  <div className="mt-4 space-y-3">
                    {actions.map((action, index) => (
                      <div
                        key={`action-${index}`}
                        className="rounded-md border border-[var(--border)] bg-[var(--background)] p-3"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <p className="text-[11px] font-semibold text-[var(--text-primary)]">
                            Step {action.step ?? index + 1}:{" "}
                            {action.title || "Recommended action"}
                          </p>

                          <div className="flex items-center gap-2">
                            {action.risk && (
                              <span className="rounded border border-[var(--border)] px-2 py-1 text-[9px] text-[var(--text-secondary)]">
                                {formatLabel(action.risk)} risk
                              </span>
                            )}

                            <CopyButton
                              value={buildResolutionCopyText(action)}
                              label="Copy resolution action"
                            />
                          </div>
                        </div>

                        <div className="mt-3 space-y-3">
                          <SummaryText>{action.summary}</SummaryText>

                          <StringList
                            title="Instructions"
                            items={action.instructions}
                          />

                          <DetailText
                            label="Expected outcome"
                            value={action.expected_outcome}
                          />

                          <StringList
                            title="Validation steps"
                            items={action.validation_steps}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </>
            ) : (
              <EmptyState>
                No recommended resolution was returned.
              </EmptyState>
            )}
          </Section>

          {/* 4. CODE ANALYSIS & PROPOSED CHANGES */}
          <Section
            title="Code Analysis & Proposed Changes"
            icon={Code2}
          >
            {codeAnalysis ? (
              <>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-md border border-[var(--border)] bg-[var(--background)] px-2 py-1 text-[9px] font-semibold uppercase text-[var(--text-secondary)]">
                    {codeStatus
                      ? formatLabel(codeStatus)
                      : "Status unavailable"}
                  </span>

                  <span className="text-[9px] text-[var(--text-muted)]">
                    {proposedChanges.length} proposed change(s)
                  </span>
                </div>

                <div className="mt-3">
                  <SummaryText>{codeAnalysis.summary}</SummaryText>
                </div>

                <div className="mt-4">
                  <StringList
                    title="Affected files"
                    items={affectedFiles}
                  />
                </div>

                {proposedChanges.length === 0 ? (
                  <div className="mt-4 rounded-md border border-dashed border-[var(--border)] bg-[var(--background)] p-3">
                    <div className="flex items-start gap-2">
                      <Info
                        size={14}
                        className="mt-0.5 shrink-0 text-[var(--text-muted)]"
                      />

                      <div>
                        <p className="text-[10px] font-semibold text-[var(--text-primary)]">
                          No code changes proposed
                        </p>

                        <p className="mt-1 text-[10px] leading-[1.7] text-[var(--text-muted)]">
                          The investigation did not return any specific code modifications. This may be because source code was unavailable or the available evidence did not justify a safe code change.
                        </p>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="mt-4 space-y-3">
                    {proposedChanges.map((change, index) => (
                      <div
                        key={`code-change-${index}`}
                        className="overflow-hidden rounded-md border border-[var(--border)]"
                      >
                        <div className="flex items-center gap-2 border-b border-[var(--border)] bg-[var(--background)] px-3 py-2">
                          <FileCode2
                            size={13}
                            className="shrink-0 text-[var(--accent)]"
                          />

                          <span className="break-all font-mono text-[10px] text-[var(--text-primary)]">
                            {change.file_path || "File path unavailable"}
                          </span>
                        </div>

                        <div className="space-y-3 p-3">
                          <DetailText
                            label="Explanation"
                            value={change.explanation}
                          />

                          {change.proposed_change && (
                            <div className="overflow-hidden rounded-md border border-[var(--border)] bg-[var(--background)]">
                              <div className="flex items-center justify-between gap-3 border-b border-[var(--border)] px-3 py-2">
                                <p className="text-[9px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                                  Proposed change
                                </p>

                                <CopyButton
                                  value={change.proposed_change}
                                  label="Copy proposed code change"
                                />
                              </div>

                              <pre className="overflow-x-auto whitespace-pre-wrap break-words p-3 font-mono text-[10px] leading-[1.7] text-[var(--text-primary)]">
                                {change.proposed_change}
                              </pre>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                <div className="mt-4 flex items-start gap-2 rounded-md border border-amber-500/20 bg-amber-500/5 p-3">
                  <ShieldAlert
                    size={14}
                    className="mt-0.5 shrink-0 text-amber-400"
                  />

                  <p className="text-[10px] leading-[1.7] text-[var(--text-secondary)]">
                    These are AI-generated proposals only. No source code has been modified or deployed by displaying this analysis. Any proposed change must be reviewed and explicitly approved before implementation.
                  </p>
                </div>
              </>
            ) : (
              <EmptyState>
                Code analysis information is not available in this investigation result.
              </EmptyState>
            )}
          </Section>

          {/* 5. INVESTIGATION LIMITATIONS */}
          <Expandable title="Investigation Limitations">
            {limitations ? (
              <>
                <SummaryText>{limitations.summary}</SummaryText>

                <div className="mt-4 space-y-4">
                  <StringList
                    title="Available information"
                    items={availableInformation}
                  />

                  <StringList
                    title="Missing information"
                    items={missingInformation}
                  />

                  <StringList
                    title="Uncertainties"
                    items={uncertainties}
                  />
                </div>
              </>
            ) : (
              <EmptyState>
                No investigation limitations were returned.
              </EmptyState>
            )}
          </Expandable>

          {/* 6. KEY FINDINGS */}
          <Expandable title="Key Findings">
            {findings.length === 0 ? (
              <EmptyState>
                No individual findings were returned by the investigation.
              </EmptyState>
            ) : (
              <div className="space-y-3">
                {findings.map((finding, index) => (
                  <div
                    key={`finding-${index}`}
                    className="rounded-md border border-[var(--border)] bg-[var(--background)] p-3"
                  >
                    <div className="flex items-start gap-2">
                      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded bg-[var(--surface-raised)] text-[9px] font-semibold text-[var(--text-secondary)]">
                        {index + 1}
                      </span>

                      <div className="min-w-0 flex-1">
                        <SummaryText>{finding.summary}</SummaryText>

                        <div className="mt-3 space-y-3">
                          <DetailText
                            label="Observed fact"
                            value={finding.fact}
                          />

                          <DetailText
                            label="Significance"
                            value={finding.significance}
                          />

                          <DetailText
                            label="Evidence reference"
                            value={finding.evidence_reference}
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Expandable>

          {/* 7. ALTERNATIVE HYPOTHESIS */}
          <Expandable title="Alternative Hypothesis">
            {alternatives.length === 0 ? (
              <EmptyState>
                No alternative hypotheses were returned.
              </EmptyState>
            ) : (
              <div className="space-y-3">
                {alternatives.map((alternative, index) => (
                  <div
                    key={`alternative-${index}`}
                    className="rounded-md border border-[var(--border)] bg-[var(--background)] p-3"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-[11px] font-semibold text-[var(--text-primary)]">
                        {alternative.title || `Hypothesis ${index + 1}`}
                      </p>

                      <ConfidenceBadge value={alternative.confidence} />
                    </div>

                    <div className="mt-3 space-y-3">
                      <SummaryText>{alternative.summary}</SummaryText>

                      <DetailText
                        label="Explanation"
                        value={alternative.explanation}
                      />

                      <StringList
                        title="Supporting evidence"
                        items={alternative.supporting_evidence}
                      />

                      <StringList
                        title="Verification steps"
                        items={alternative.verification_steps}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Expandable>

          {/* RAW INVESTIGATION RESULT */}
          <Expandable title="View raw investigation JSON">
            <pre className="max-h-[600px] overflow-auto whitespace-pre-wrap break-words font-mono text-[10px] leading-[1.7] text-[var(--text-secondary)]">
              {JSON.stringify(result, null, 2)}
            </pre>
          </Expandable>
        </>
      )}
    </div>
  );
}
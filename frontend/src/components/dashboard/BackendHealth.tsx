
"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Server,
  CircleAlert,
  CheckCircle2,
  RefreshCw,
  LoaderCircle,
} from "lucide-react";
import { apiGet, ApiError } from "@/lib/api";

type HealthStatus = "checking" | "connected" | "unavailable";

interface BackendHealthProps {
  compact?: boolean;
}

export default function BackendHealth({
  compact = false,
}: BackendHealthProps) {
  const [status, setStatus] = useState<HealthStatus>("checking");
  const [error, setError] = useState("");
  const [httpStatus, setHttpStatus] = useState<number | null>(null);
  const [retrying, setRetrying] = useState(false);

  const checkHealth = useCallback(async () => {
    setStatus("checking");
    setError("");
    setHttpStatus(null);

    try {
      await apiGet<Record<string, unknown>>("/api/v1/health/");
      setStatus("connected");
    } catch (err) {
      setStatus("unavailable");

      if (err instanceof ApiError) {
        setError(err.message);
        setHttpStatus(err.status ?? null);
      } else {
        setError("An unexpected error occurred.");
      }
    }
  }, []);

  useEffect(() => {
    void checkHealth();
  }, [checkHealth]);

  async function handleRetry() {
    setRetrying(true);
    await checkHealth();
    setRetrying(false);
  }

  const isConnected = status === "connected";
  const isChecking = status === "checking";

  const statusText = isConnected
    ? "Connected"
    : status === "unavailable"
      ? "Unavailable"
      : "Checking";

  const statusColor = isConnected
    ? "text-emerald-400"
    : status === "unavailable"
      ? "text-rose-400"
      : "text-amber-400";

  const dotColor = isConnected
    ? "bg-emerald-400"
    : status === "unavailable"
      ? "bg-rose-400"
      : "bg-amber-400";

  // COMPACT HEADER VERSION
  if (compact) {
    return (
      <div
        className="flex h-8 shrink-0 items-center gap-2 rounded-md border border-[var(--border)] bg-[var(--surface)] px-3"
        title={
          status === "unavailable"
            ? `Backend unavailable: ${error}${
                httpStatus ? ` (HTTP ${httpStatus})` : ""
              }`
            : `Backend API: ${statusText}`
        }
      >
        <Server size={13} className="text-[var(--text-muted)]" />

        <span
          className={`h-1.5 w-1.5 rounded-full ${dotColor} ${
            isChecking ? "animate-pulse" : ""
          }`}
        />

        <span className={`whitespace-nowrap text-[10px] font-medium ${statusColor}`}>
          API {statusText}
        </span>

        {status === "unavailable" && (
          <button
            type="button"
            onClick={() => void handleRetry()}
            disabled={retrying}
            title="Retry backend health check"
            aria-label="Retry backend health check"
            className="ml-1 rounded p-1 text-[var(--text-secondary)] transition hover:bg-[var(--surface-hover)] hover:text-white disabled:opacity-50"
          >
            <RefreshCw
              size={12}
              className={retrying ? "animate-spin" : ""}
            />
          </button>
        )}
      </div>
    );
  }

  // FULL PANEL VERSION
  return (
    <section className="overflow-hidden rounded-lg border border-[var(--border)] bg-[var(--surface)]">
      <div className="flex items-center justify-between border-b border-[var(--border-subtle)] px-5 py-3.5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-7 w-7 items-center justify-center rounded-md bg-[var(--neutral-soft)]">
            <Server size={15} className="text-[var(--neutral)]" />
          </div>

          <div>
            <h2 className="text-[12px] font-semibold text-[var(--text-primary)]">
              Backend API
            </h2>
            <p className="mt-0.5 text-[10px] text-[var(--text-muted)]">
              Service health and connectivity
            </p>
          </div>
        </div>

        <span
          className={`flex items-center gap-1.5 rounded-md border px-2.5 py-1 text-[10px] ${
            isConnected
              ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-400"
              : status === "unavailable"
                ? "border-rose-500/20 bg-rose-500/10 text-rose-400"
                : "border-[var(--border)] bg-[var(--surface-raised)] text-[var(--text-secondary)]"
          }`}
        >
          <span className={`h-1.5 w-1.5 rounded-full ${dotColor}`} />
          {statusText}
        </span>
      </div>

      <div className="flex flex-col gap-4 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <div
            className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-md ${
              isConnected
                ? "bg-emerald-500/10"
                : status === "unavailable"
                  ? "bg-rose-500/10"
                  : "bg-[var(--neutral-soft)]"
            }`}
          >
            {isConnected ? (
              <CheckCircle2 size={17} className="text-emerald-400" />
            ) : isChecking ? (
              <LoaderCircle size={17} className="animate-spin text-[var(--neutral)]" />
            ) : (
              <CircleAlert size={17} className="text-rose-400" />
            )}
          </div>

          <div>
            <p className="text-[12px] font-medium text-[var(--text-primary)]">
              {isConnected
                ? "Backend API is responding"
                : isChecking
                  ? "Checking backend connectivity..."
                  : "Backend health check failed"}
            </p>

            <p className="mt-1 max-w-2xl break-words text-[11px] leading-5 text-[var(--text-secondary)]">
              {isConnected
                ? "The health endpoint responded successfully."
                : isChecking
                  ? "Waiting for a response from the FastAPI health endpoint."
                  : error}
            </p>

            {httpStatus !== null && (
              <p className="mt-1 font-mono text-[10px] text-[var(--text-muted)]">
                HTTP status: {httpStatus}
              </p>
            )}
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-3">
          <div className="rounded-md border border-[var(--border-subtle)] bg-[var(--background)] px-3 py-2">
            <p className="text-[9px] font-medium uppercase tracking-wider text-[var(--text-muted)]">
              Health endpoint
            </p>
            <p className="mt-1 font-mono text-[10px] text-[var(--text-secondary)]">
              /api/v1/health/
            </p>
          </div>

          <button
            onClick={() => void handleRetry()}
            disabled={retrying || isChecking}
            className="flex h-9 items-center gap-2 rounded-md border border-[var(--border)] px-3 text-[11px] font-medium text-[var(--text-secondary)] transition hover:bg-[var(--surface-hover)] hover:text-white disabled:cursor-not-allowed disabled:opacity-50"
          >
            <RefreshCw
              size={13}
              className={retrying ? "animate-spin" : ""}
            />
            Retry
          </button>
        </div>
      </div>
    </section>
  );
}

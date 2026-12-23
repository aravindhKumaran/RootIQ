
"use client";

import { useCallback, useEffect, useState } from "react";

import {
  BriefcaseBusiness,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  BrainCircuit,
  ClipboardCheck,
  ArrowUpRight,
  RefreshCw,
  AlertCircle,
} from "lucide-react";

import PipelineAnalytics from "@/components/dashboard/PipelineAnalytics";
import DashboardOutcomeCharts from "@/components/dashboard/DashboardOutcomeCharts";
import RecentIncidentsTable from "@/components/dashboard/RecentIncidentsTable";

import {
  getDashboardData,
  type DashboardData,
} from "@/lib/dashboard";

export default function Home() {
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const metrics = dashboard?.metrics ?? null;

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await getDashboardData();
      setDashboard(data);
    } catch (err) {
      console.error("Dashboard data error:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Unable to load dashboard data."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  const metricCards = [
    {
      label: "Total Jobs",
      value: metrics?.totalJobs,
      description: "Registered pipeline jobs",
      icon: BriefcaseBusiness,
      color: "text-blue-400",
      iconBg: "bg-blue-500/10",
    },
    {
      label: "Successful Runs",
      value: metrics?.successfulRuns,
      description: "Successfully completed",
      icon: CheckCircle2,
      color: "text-emerald-400",
      iconBg: "bg-emerald-500/10",
    },
    {
      label: "Failed Runs",
      value: metrics?.failedRuns,
      description: "Pipeline execution failures",
      icon: XCircle,
      color: "text-rose-400",
      iconBg: "bg-rose-500/10",
    },
    {
      label: "Open Incidents",
      value: metrics?.openIncidents,
      description: "Incidents requiring attention",
      icon: AlertTriangle,
      color: "text-amber-400",
      iconBg: "bg-amber-500/10",
    },
    {
      label: "Investigations",
      value: metrics?.investigations,
      description: "AI investigation records",
      icon: BrainCircuit,
      color: "text-violet-400",
      iconBg: "bg-violet-500/10",
    },
    {
      label: "Pending Reviews",
      value: metrics?.pendingReviews,
      description: "Awaiting human decision",
      icon: ClipboardCheck,
      color: "text-orange-400",
      iconBg: "bg-orange-500/10",
    },
  ];

  return (
    <div className="space-y-5">

      {/* PAGE HEADING */}
      <section className="flex items-start justify-between">
        <div>
          <h1 className="text-[20px] font-semibold tracking-tight text-[var(--text-primary)]">
            Platform Overview
          </h1>

          <p className="mt-1 text-[12px] text-[var(--text-secondary)]">
            Monitor pipeline health, incidents and AI investigations.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1.5 text-[10px] text-[var(--text-muted)]">
            <span
              className={`h-1.5 w-1.5 rounded-full ${
                loading
                  ? "bg-amber-400 animate-pulse"
                  : error
                    ? "bg-rose-400"
                    : "bg-emerald-400"
              }`}
            />

            {loading
              ? "Loading data"
              : error
                ? "Data unavailable"
                : "Live data"}
          </div>

          <button
            type="button"
            onClick={() => void loadDashboard()}
            disabled={loading}
            className="flex h-8 items-center gap-1.5 rounded-md border border-[var(--border)] bg-[var(--surface)] px-2.5 text-[10px] font-medium text-[var(--text-secondary)] transition-colors hover:border-[#2B3748] hover:text-[var(--text-primary)] disabled:cursor-not-allowed disabled:opacity-50"
          >
            <RefreshCw
              size={12}
              className={loading ? "animate-spin" : ""}
            />
            Refresh
          </button>
        </div>
      </section>

      {/* SIX KPI CARDS */}
      <section className="grid grid-cols-2 gap-3 xl:grid-cols-6">
        {metricCards.map((metric) => {
          const Icon = metric.icon;

          return (
            <div
              key={metric.label}
              className="min-w-0 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-3 py-4 transition-colors hover:border-[#2B3748]"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[11px] font-medium text-[var(--text-secondary)]">
                  {metric.label}
                </span>

                <div
                  className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-md ${metric.iconBg}`}
                >
                  <Icon size={16} className={metric.color} />
                </div>
              </div>

              <div className="mt-3 flex items-end justify-between">
                <span className="text-[26px] font-semibold leading-none tracking-tight text-[var(--text-primary)]">
                  {loading && !metrics
                    ? "…"
                    : metric.value ?? "—"}
                </span>

                <ArrowUpRight
                  size={14}
                  className="mb-0.5 shrink-0 text-[var(--text-muted)]"
                />
              </div>

              <p className="mt-2 text-[10px] text-[var(--text-muted)]">
                {metric.description}
              </p>
            </div>
          );
        })}
      </section>

      {/* METRICS ERROR */}
      {error && (
        <section className="flex items-start gap-3 rounded-lg border border-rose-500/20 bg-rose-500/5 px-4 py-3">
          <AlertCircle
            size={16}
            className="mt-0.5 shrink-0 text-rose-400"
          />

          <div>
            <p className="text-[11px] font-medium text-rose-400">
              Unable to load dashboard metrics
            </p>

            <p className="mt-1 text-[11px] text-[var(--text-secondary)]">
              {error}
            </p>
          </div>
        </section>
      )}

      {/* PIPELINE ANALYTICS */}
      <PipelineAnalytics
        pipelineTrends={dashboard?.pipelineTrends ?? []}
        incidentDistribution={dashboard?.incidentDistribution ?? []}
        loading={loading}
      />

      {/* ADDITIONAL DASHBOARD ANALYTICS */}
      <DashboardOutcomeCharts
        investigationOutcomes={
          dashboard?.investigationOutcomes ?? {
            completed: 0,
            requiresReview: 0,
            failed: 0,
          }
        }
        runOutcomes={
          dashboard?.runOutcomes ?? {
            total: 0,
            success: 0,
            failure: 0,
            other: 0,
          }
        }
        investigationStatus={
          dashboard?.investigationStatus ?? {
            pending: 0,
            running: 0,
            completed: 0,
            failed: 0,
            other: {},
          }
        }
        loading={loading}
      />

      {/* RECENT INCIDENTS TABLE */}
      <RecentIncidentsTable
        incidents={dashboard?.incidents ?? []}
      />

    </div>
  );
}

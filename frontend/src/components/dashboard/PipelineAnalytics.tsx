
"use client";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";

import type {
  PipelineTrend,
  IncidentDistribution,
} from "@/lib/dashboard";

interface PipelineAnalyticsProps {
  pipelineTrends: PipelineTrend[];
  incidentDistribution: IncidentDistribution[];
  loading: boolean;
}

const SEVERITY_COLORS: Record<string, string> = {
  critical: "#F43F5E",
  high: "#F97316",
  medium: "#EAB308",
  low: "#3B82F6",
};

const tooltipStyle = {
  backgroundColor: "#111722",
  border: "1px solid #263244",
  borderRadius: "6px",
  color: "#F1F3F7",
  fontSize: "11px",
};

export default function PipelineAnalytics({
  pipelineTrends,
  incidentDistribution,
  loading,
}: PipelineAnalyticsProps) {
  const totalIncidents = incidentDistribution.reduce(
    (total, item) => total + item.count,
    0
  );

  const hasPipelineData = pipelineTrends.length > 0;
  const hasIncidentData = totalIncidents > 0;

  const formattedTrends = pipelineTrends.map((item) => ({
    ...item,
    date: new Date(`${item.date}T00:00:00`).toLocaleDateString(
      "en-IN",
      {
        day: "2-digit",
        month: "short",
      }
    ),
  }));

  return (
    <section className="grid grid-cols-1 gap-4 xl:grid-cols-[1.65fr_1fr]">

      {/* LEFT: PIPELINE EXECUTION TRENDS */}
      <div className="min-w-0 rounded-lg border border-[var(--border)] bg-[var(--surface)] p-5">
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-[13px] font-semibold text-[var(--text-primary)]">
              Pipeline Execution Trends
            </h2>

            <p className="mt-1 text-[11px] text-[var(--text-muted)]">
              Successful and failed executions over time
            </p>
          </div>

          <span className="shrink-0 rounded-md border border-[var(--border)] px-2 py-1 text-[9px] text-[var(--text-muted)]">
            All available data
          </span>
        </div>

        <div className="mt-6 h-[260px] w-full">
          {loading ? (
            <div className="flex h-full items-center justify-center text-[11px] text-[var(--text-muted)]">
              Loading execution data...
            </div>
          ) : !hasPipelineData ? (
            <div className="flex h-full items-center justify-center text-[11px] text-[var(--text-muted)]">
              No pipeline execution data available.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={formattedTrends}
                margin={{
                  top: 10,
                  right: 12,
                  left: -18,
                  bottom: 0,
                }}
              >
                <CartesianGrid
                  stroke="#202936"
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis
                  dataKey="date"
                  tick={{
                    fill: "#929BAA",
                    fontSize: 10,
                  }}
                  axisLine={false}
                  tickLine={false}
                  minTickGap={20}
                />

                <YAxis
                  allowDecimals={false}
                  tick={{
                    fill: "#929BAA",
                    fontSize: 10,
                  }}
                  axisLine={false}
                  tickLine={false}
                />

                <Tooltip
                  contentStyle={tooltipStyle}
                  cursor={{
                    stroke: "#39475B",
                    strokeDasharray: "3 3",
                  }}
                />

                <Line
                  type="monotone"
                  dataKey="successful"
                  name="Successful"
                  stroke="#10B981"
                  strokeWidth={2}
                  dot={{
                    r: 3,
                    fill: "#10B981",
                    strokeWidth: 0,
                  }}
                  activeDot={{ r: 5 }}
                />

                <Line
                  type="monotone"
                  dataKey="failed"
                  name="Failed"
                  stroke="#F43F5E"
                  strokeWidth={2}
                  dot={{
                    r: 3,
                    fill: "#F43F5E",
                    strokeWidth: 0,
                  }}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="mt-3 flex items-center justify-center gap-6">
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            <span className="text-[10px] text-[var(--text-secondary)]">
              Successful
            </span>
          </div>

          <div className="flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-rose-500" />
            <span className="text-[10px] text-[var(--text-secondary)]">
              Failed
            </span>
          </div>
        </div>
      </div>

      {/* RIGHT: INCIDENT DISTRIBUTION */}
      <div className="min-w-0 rounded-lg border border-[var(--border)] bg-[var(--surface)] p-5">
        <div>
          <h2 className="text-[13px] font-semibold text-[var(--text-primary)]">
            Incident Distribution
          </h2>

          <p className="mt-1 text-[11px] text-[var(--text-muted)]">
            Incidents grouped by severity
          </p>
        </div>

        <div className="relative mt-3 h-[210px] w-full">
          {loading ? (
            <div className="flex h-full items-center justify-center text-[11px] text-[var(--text-muted)]">
              Loading incident data...
            </div>
          ) : !hasIncidentData ? (
            <div className="flex h-full items-center justify-center text-[11px] text-[var(--text-muted)]">
              No incidents recorded.
            </div>
          ) : (
            <>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={incidentDistribution.filter(
                      (item) => item.count > 0
                    )}
                    dataKey="count"
                    nameKey="severity"
                    cx="50%"
                    cy="50%"
                    innerRadius={58}
                    outerRadius={82}
                    paddingAngle={3}
                    stroke="none"
                  >
                    {incidentDistribution
                      .filter((item) => item.count > 0)
                      .map((item) => (
                        <Cell
                          key={item.severity}
                          fill={SEVERITY_COLORS[item.severity]}
                        />
                      ))}
                  </Pie>

                  <Tooltip
                    contentStyle={tooltipStyle}
                    formatter={(value, name) => [
                      value,
                      String(name).charAt(0).toUpperCase() +
                        String(name).slice(1),
                    ]}
                  />
                </PieChart>
              </ResponsiveContainer>

              <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-[25px] font-semibold leading-none text-[var(--text-primary)]">
                  {totalIncidents}
                </span>

                <span className="mt-1 text-[9px] text-[var(--text-muted)]">
                  Total incidents
                </span>
              </div>
            </>
          )}
        </div>

        {/* SEVERITY LEGEND */}
        <div className="mt-2 grid grid-cols-2 gap-x-4 gap-y-3">
          {incidentDistribution.map((item) => (
            <div
              key={item.severity}
              className="flex items-center justify-between gap-2"
            >
              <div className="flex items-center gap-2">
                <span
                  className="h-2 w-2 shrink-0 rounded-full"
                  style={{
                    backgroundColor:
                      SEVERITY_COLORS[item.severity],
                  }}
                />

                <span className="text-[10px] capitalize text-[var(--text-secondary)]">
                  {item.severity}
                </span>
              </div>

              <span className="text-[11px] font-medium tabular-nums text-[var(--text-primary)]">
                {item.count}
              </span>
            </div>
          ))}
        </div>
      </div>

    </section>
  );
}

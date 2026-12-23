
"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type {
  InvestigationOutcomes,
  RunOutcomes,
  InvestigationStatus,
} from "@/lib/dashboard";

interface DashboardOutcomeChartsProps {
  investigationOutcomes: InvestigationOutcomes;
  runOutcomes: RunOutcomes;
  investigationStatus: InvestigationStatus;
  loading: boolean;
}

const outcomeColors = {
  completed: "#22C55E",
  requiresReview: "#EAB308",
  failed: "#F43F5E",
};

const statusColors = {
  pending: "#EAB308",
  running: "#3B82F6",
  completed: "#22C55E",
  failed: "#F43F5E",
  other: "#929BAA",
};

function ChartCard({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children: React.ReactNode;
}) {
  return (
    <section className="min-w-0 rounded-xl border border-[#202936] bg-[#0E131D] p-4">
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-[#F1F3F7]">
          {title}
        </h3>
        <p className="mt-1 text-xs text-[#929BAA]">
          {subtitle}
        </p>
      </div>
      {children}
    </section>
  );
}

function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex h-[220px] items-center justify-center text-center text-xs text-[#929BAA]">
      {message}
    </div>
  );
}

export default function DashboardOutcomeCharts({
  investigationOutcomes,
  runOutcomes,
  investigationStatus,
  loading,
}: DashboardOutcomeChartsProps) {
  const outcomeData = [
    {
      name: "Completed",
      count: investigationOutcomes.completed,
      color: outcomeColors.completed,
    },
    {
      name: "Requires Review",
      count: investigationOutcomes.requiresReview,
      color: outcomeColors.requiresReview,
    },
    {
      name: "Failed",
      count: investigationOutcomes.failed,
      color: outcomeColors.failed,
    },
  ];

  const statusData = [
    {
      name: "Pending",
      count: investigationStatus.pending,
      color: statusColors.pending,
    },
    {
      name: "Running",
      count: investigationStatus.running,
      color: statusColors.running,
    },
    {
      name: "Completed",
      count: investigationStatus.completed,
      color: statusColors.completed,
    },
    {
      name: "Failed",
      count: investigationStatus.failed,
      color: statusColors.failed,
    },
    ...Object.entries(investigationStatus.other).map(
      ([name, count]) => ({
        name,
        count,
        color: statusColors.other,
      })
    ),
  ];

  const totalInvestigationOutcomes =
    investigationOutcomes.completed +
    investigationOutcomes.requiresReview +
    investigationOutcomes.failed;

  const totalInvestigationStatuses =
    investigationStatus.pending +
    investigationStatus.running +
    investigationStatus.completed +
    investigationStatus.failed +
    Object.values(investigationStatus.other).reduce(
      (sum, count) => sum + count,
      0
    );

  const successPercentage =
    runOutcomes.total > 0
      ? (runOutcomes.success / runOutcomes.total) * 100
      : 0;

  const failurePercentage =
    runOutcomes.total > 0
      ? (runOutcomes.failure / runOutcomes.total) * 100
      : 0;

  const otherPercentage =
    runOutcomes.total > 0
      ? (runOutcomes.other / runOutcomes.total) * 100
      : 0;

  if (loading) {
    return (
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        {[1, 2, 3].map((item) => (
          <div
            key={item}
            className="h-[310px] animate-pulse rounded-xl border border-[#202936] bg-[#0E131D]"
          />
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
      {/* Investigation Outcomes */}
      <ChartCard
        title="Investigation Outcomes"
        subtitle="Breakdown of investigation execution results"
      >
        {totalInvestigationOutcomes === 0 ? (
          <EmptyState message="No investigation outcome data available." />
        ) : (
          <div className="h-[220px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={outcomeData}
                layout="vertical"
                margin={{
                  top: 5,
                  right: 15,
                  left: 5,
                  bottom: 5,
                }}
              >
                <CartesianGrid
                  stroke="#202936"
                  strokeDasharray="3 3"
                  horizontal={false}
                />

                <XAxis
                  type="number"
                  allowDecimals={false}
                  tick={{ fill: "#929BAA", fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  type="category"
                  dataKey="name"
                  width={105}
                  tick={{ fill: "#C4CAD4", fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                />

                <Tooltip
                  contentStyle={{
                    backgroundColor: "#111722",
                    border: "1px solid #202936",
                    borderRadius: "8px",
                    color: "#F1F3F7",
                    fontSize: "12px",
                  }}
                  formatter={(value) => [value, "Investigations"]}
                  cursor={{ fill: "#202936", opacity: 0.3 }}
                />

                <Bar
                  dataKey="count"
                  name="Investigations"
                  barSize={24}
                  radius={[0, 5, 5, 0]}
                >
                  {outcomeData.map((entry) => (
                    <Cell
                      key={entry.name}
                      fill={entry.color}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </ChartCard>

      {/* Run Outcomes */}
      <ChartCard
        title="Run Outcomes"
        subtitle="Success and failure distribution across all runs"
      >
        {runOutcomes.total === 0 ? (
          <EmptyState message="No pipeline run data available." />
        ) : (
          <div className="flex h-[220px] flex-col justify-center">
            <div className="mb-6">
              <p className="text-xs text-[#929BAA]">
                Total pipeline runs
              </p>
              <p className="mt-1 text-3xl font-semibold tracking-tight text-[#F1F3F7]">
                {runOutcomes.total.toLocaleString()}
              </p>
            </div>

            <div className="mb-2 flex h-3 w-full overflow-hidden rounded-full bg-[#202936]">
              {successPercentage > 0 && (
                <div
                  className="h-full bg-[#22C55E]"
                  style={{ width: `${successPercentage}%` }}
                />
              )}

              {failurePercentage > 0 && (
                <div
                  className="h-full bg-[#F43F5E]"
                  style={{ width: `${failurePercentage}%` }}
                />
              )}

              {otherPercentage > 0 && (
                <div
                  className="h-full bg-[#929BAA]"
                  style={{ width: `${otherPercentage}%` }}
                />
              )}
            </div>

            <div className="mt-5 space-y-4">
              {[
                {
                  label: "Successful",
                  count: runOutcomes.success,
                  percentage: successPercentage,
                  color: "#22C55E",
                },
                {
                  label: "Failed",
                  count: runOutcomes.failure,
                  percentage: failurePercentage,
                  color: "#F43F5E",
                },
                {
                  label: "Other",
                  count: runOutcomes.other,
                  percentage: otherPercentage,
                  color: "#929BAA",
                },
              ].map((item) => (
                <div
                  key={item.label}
                  className="flex items-center justify-between"
                >
                  <div className="flex items-center gap-2">
                    <span
                      className="h-2 w-2 rounded-full"
                      style={{ backgroundColor: item.color }}
                    />
                    <span className="text-xs text-[#C4CAD4]">
                      {item.label}
                    </span>
                  </div>

                  <div className="flex items-center gap-3">
                    <span className="text-xs font-medium text-[#F1F3F7]">
                      {item.count}
                    </span>
                    <span className="w-12 text-right text-xs text-[#929BAA]">
                      {item.percentage.toFixed(1)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </ChartCard>

      {/* Investigation Status */}
      <ChartCard
        title="Investigation Status"
        subtitle="Current status of all investigations"
      >
        {totalInvestigationStatuses === 0 ? (
          <EmptyState message="No investigation status data available." />
        ) : (
          <div className="h-[220px] space-y-4 overflow-y-auto pr-1">
            {statusData.map((item) => {
              const percentage =
                (item.count / totalInvestigationStatuses) * 100;

              return (
                <div key={item.name}>
                  <div className="mb-1.5 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span
                        className="h-2 w-2 rounded-full"
                        style={{
                          backgroundColor: item.color,
                        }}
                      />

                      <span className="text-xs text-[#C4CAD4]">
                        {item.name}
                      </span>
                    </div>

                    <div className="flex items-center gap-2">
                      <span className="text-xs font-medium text-[#F1F3F7]">
                        {item.count}
                      </span>
                      <span className="w-10 text-right text-[11px] text-[#929BAA]">
                        {percentage.toFixed(1)}%
                      </span>
                    </div>
                  </div>

                  <div className="h-1.5 overflow-hidden rounded-full bg-[#202936]">
                    <div
                      className="h-full rounded-full"
                      style={{
                        width: `${percentage}%`,
                        backgroundColor: item.color,
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </ChartCard>
    </div>
  );
}

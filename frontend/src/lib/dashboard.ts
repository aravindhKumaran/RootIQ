
import {
  getAllJobs,
  getAllIncidents,
  getJobRuns,
  getInvestigationsByIncident,
  getHumanReviewsByIncident,
  type Incident,
  type JobRun,
  type Investigation,
} from "@/lib/api";

export interface DashboardMetrics {
  totalJobs: number;
  successfulRuns: number;
  failedRuns: number;
  openIncidents: number;
  investigations: number;
  pendingReviews: number;
}

export interface PipelineTrend {
  date: string;
  successful: number;
  failed: number;
}

export interface IncidentDistribution {
  severity: string;
  count: number;
}

export interface InvestigationOutcomes {
  completed: number;
  requiresReview: number;
  failed: number;
}

export interface RunOutcomes {
  total: number;
  success: number;
  failure: number;
  other: number;
}

export interface InvestigationStatus {
  pending: number;
  running: number;
  completed: number;
  failed: number;
  other: Record<string, number>;
}

export interface DashboardData {
  metrics: DashboardMetrics;
  pipelineTrends: PipelineTrend[];
  incidentDistribution: IncidentDistribution[];
  investigationOutcomes: InvestigationOutcomes;
  runOutcomes: RunOutcomes;
  investigationStatus: InvestigationStatus;
  incidents: Incident[];
}

function normalizeStatus(
  status: string | null | undefined
): string {
  return (status ?? "").toLowerCase().trim();
}

export async function getDashboardData(): Promise<DashboardData> {
  // Fetch jobs and incidents.
  const [jobs, incidents] = await Promise.all([
    getAllJobs(),
    getAllIncidents(),
  ]);

  // Fetch runs for every job.
  const runsByJob: JobRun[][] = await Promise.all(
    jobs.map((job) => getJobRuns(job.id))
  );

  const allRuns = runsByJob.flat();

  // Fetch investigations and human reviews for every incident.
  const incidentData = await Promise.all(
    incidents.map(async (incident) => {
      const [investigations, reviews] = await Promise.all([
        getInvestigationsByIncident(incident.id),
        getHumanReviewsByIncident(incident.id),
      ]);

      return { investigations, reviews };
    })
  );

  const allInvestigations: Investigation[] =
    incidentData.flatMap((item) => item.investigations);

  const allReviews = incidentData.flatMap(
    (item) => item.reviews
  );

  // Identify investigations that have already received a review.
  const reviewedInvestigationIds = new Set(
    allReviews.map((review) => review.investigation_id)
  );

  const pendingReviews = allInvestigations.filter(
    (investigation) =>
      normalizeStatus(investigation.investigation_status) ===
        "completed" &&
      !reviewedInvestigationIds.has(investigation.id)
  ).length;

  // --------------------------------------------------
  // Pipeline execution trends
  // --------------------------------------------------

  const trendsByDate = new Map<string, PipelineTrend>();

  allRuns.forEach((run) => {
    const timestamp = run.started_at ?? run.created_at;
    const date = new Date(timestamp).toISOString().slice(0, 10);

    if (!trendsByDate.has(date)) {
      trendsByDate.set(date, {
        date,
        successful: 0,
        failed: 0,
      });
    }

    const entry = trendsByDate.get(date)!;

    if (run.run_status === "success") {
      entry.successful += 1;
    } else if (run.run_status === "failed") {
      entry.failed += 1;
    }
  });

  const pipelineTrends = Array.from(trendsByDate.values()).sort(
    (a, b) => a.date.localeCompare(b.date)
  );

  // --------------------------------------------------
  // Incident distribution
  // --------------------------------------------------

  const severityOrder = [
    "critical",
    "high",
    "medium",
    "low",
  ];

  const incidentDistribution: IncidentDistribution[] =
    severityOrder.map((severity) => ({
      severity,
      count: incidents.filter(
        (incident) => incident.severity === severity
      ).length,
    }));

  // --------------------------------------------------
  // Investigation outcomes
  // Completed / Requires Review / Failed
  // --------------------------------------------------

  const investigationOutcomes: InvestigationOutcomes = {
    completed: 0,
    requiresReview: 0,
    failed: 0,
  };

  allInvestigations.forEach((investigation) => {
    const status = normalizeStatus(
      investigation.investigation_status
    );

    if (status === "completed") {
      investigationOutcomes.completed += 1;
    } else if (status === "requires_review") {
      investigationOutcomes.requiresReview += 1;
    } else if (status === "failed") {
      investigationOutcomes.failed += 1;
    }
  });

  // --------------------------------------------------
  // Run outcomes
  // Success / Failure / Other
  // --------------------------------------------------

  let successfulRunCount = 0;
  let failedRunCount = 0;

  allRuns.forEach((run) => {
    const status = normalizeStatus(run.run_status);

    if (status === "success" || status === "succeeded") {
      successfulRunCount += 1;
    } else if (
      status === "failed" ||
      status === "timeout" ||
      status === "timed_out" ||
      status === "timed-out"
    ) {
      failedRunCount += 1;
    }
  });

  const runOutcomes: RunOutcomes = {
    total: allRuns.length,
    success: successfulRunCount,
    failure: failedRunCount,
    other: allRuns.length - successfulRunCount - failedRunCount,
  };

  // --------------------------------------------------
  // Investigation status distribution
  // Pending / Running / Completed / Failed / Other
  // --------------------------------------------------

  const investigationStatus: InvestigationStatus = {
    pending: 0,
    running: 0,
    completed: 0,
    failed: 0,
    other: {},
  };

  allInvestigations.forEach((investigation) => {
    const status = normalizeStatus(
      investigation.investigation_status
    );

    if (status === "pending" || status === "queued") {
      investigationStatus.pending += 1;
    } else if (
      status === "running" ||
      status === "in_progress"
    ) {
      investigationStatus.running += 1;
    } else if (status === "completed") {
      investigationStatus.completed += 1;
    } else if (status === "failed" || status === "error") {
      investigationStatus.failed += 1;
    } else if (status) {
      investigationStatus.other[status] =
        (investigationStatus.other[status] ?? 0) + 1;
    }
  });

  // --------------------------------------------------
  // Return dashboard data
  // --------------------------------------------------

  return {
    metrics: {
      totalJobs: jobs.length,

      successfulRuns: allRuns.filter(
        (run) => run.run_status === "success"
      ).length,

      failedRuns: allRuns.filter(
        (run) => run.run_status === "failed"
      ).length,

      openIncidents: incidents.filter(
        (incident) => incident.status === "open"
      ).length,

      investigations: allInvestigations.length,

      pendingReviews,
    },

    pipelineTrends,
    incidentDistribution,
    investigationOutcomes,
    runOutcomes,
    investigationStatus,

    // Used by the Recent Incidents table.
    incidents,
  };
}

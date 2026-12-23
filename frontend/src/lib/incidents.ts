
import {
  getIncidentById,
  getAllJobs,
  getJobRuns,
  getInvestigationsByIncident,
  getHumanReviewsByIncident,
  type Incident,
  type Job,
  type JobRun,
  type Investigation,
  type HumanReview,
} from "@/lib/api";

// --------------------------------------------------
// INCIDENT WORKSPACE DATA
// --------------------------------------------------

export interface IncidentWorkspaceData {
  incident: Incident;
  job: Job | null;
  jobRun: JobRun | null;
  investigations: Investigation[];
  humanReviews: HumanReview[];
}

// --------------------------------------------------
// LOAD INCIDENT WORKSPACE
// --------------------------------------------------

export async function getIncidentWorkspace(
  incidentId: number
): Promise<IncidentWorkspaceData> {

  // Fetch the primary incident and related investigation data.
  const [
    incident,
    jobs,
    investigations,
    humanReviews,
  ] = await Promise.all([
    getIncidentById(incidentId),
    getAllJobs(),
    getInvestigationsByIncident(incidentId),
    getHumanReviewsByIncident(incidentId),
  ]);

  // Retrieve job runs to identify the run linked to this incident.
  const runsByJob = await Promise.all(
    jobs.map(async (job) => ({
      job,
      runs: await getJobRuns(job.id),
    }))
  );

  let matchedJob: Job | null = null;
  let matchedJobRun: JobRun | null = null;

  for (const item of runsByJob) {
    const matchingRun = item.runs.find(
      (run) => run.id === incident.job_run_id
    );

    if (matchingRun) {
      matchedJob = item.job;
      matchedJobRun = matchingRun;
      break;
    }
  }

  return {
    incident,
    job: matchedJob,
    jobRun: matchedJobRun,
    investigations: [...investigations].sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    ),
    humanReviews: [...humanReviews].sort(
      (a, b) =>
        new Date(b.reviewed_at).getTime() -
        new Date(a.reviewed_at).getTime()
    ),
  };
}

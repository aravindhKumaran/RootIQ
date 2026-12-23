
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "");

export class ApiError extends Error {
  constructor(
    message: string,
    public status?: number
  ) {
    super(message);
    this.name = "ApiError";
  }
}

// --------------------------------------------------
// BASE API REQUEST
// --------------------------------------------------

async function apiRequest<T>(
  endpoint: string,
  method: "GET" | "POST",
  body?: unknown
): Promise<T> {
  if (!API_BASE_URL) {
    throw new ApiError("NEXT_PUBLIC_API_BASE_URL is not configured.");
  }

  const controller = new AbortController();

  const timeout = setTimeout(() => {
    controller.abort();
  }, 10000);

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method,
      headers: {
        Accept: "application/json",
        ...(method === "POST" ? { "Content-Type": "application/json" } : {}),
      },
      ...(method === "POST" ? { body: JSON.stringify(body) } : {}),
      cache: "no-store",
      signal: controller.signal,
    });

    if (!response.ok) {
      const message = await response.text();

      throw new ApiError(
        message || `Request failed (${response.status})`,
        response.status
      );
    }

    if (response.status === 204) {
      return undefined as T;
    }

    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }

    if (error instanceof Error && error.name === "AbortError") {
      throw new ApiError("Backend request timed out.");
    }

    throw new ApiError("Unable to connect to the backend API.");
  } finally {
    clearTimeout(timeout);
  }
}

// --------------------------------------------------
// BASE API GET
// --------------------------------------------------

export async function apiGet<T>(endpoint: string): Promise<T> {
  return apiRequest<T>(endpoint, "GET");
}

// --------------------------------------------------
// BASE API POST
// --------------------------------------------------

export async function apiPost<T>(
  endpoint: string,
  body: unknown
): Promise<T> {
  return apiRequest<T>(endpoint, "POST", body);
}

// --------------------------------------------------
// PAGINATED API GET
// --------------------------------------------------

export async function apiGetAll<T>(
  endpoint: string,
  limit: number = 100
): Promise<T[]> {
  const allRecords: T[] = [];
  let offset = 0;

  while (true) {
    const separator = endpoint.includes("?") ? "&" : "?";

    const batch = await apiGet<T[]>(
      `${endpoint}${separator}limit=${limit}&offset=${offset}`
    );

    if (!Array.isArray(batch)) {
      throw new ApiError(
        `Unexpected API response: expected an array from ${endpoint}`
      );
    }

    allRecords.push(...batch);

    if (batch.length < limit) {
      break;
    }

    offset += limit;
  }

  return allRecords;
}

// --------------------------------------------------
// API RESPONSE TYPES
// --------------------------------------------------

export interface Job {
  id: number;
  source_platform: string;
  external_job_id: string;
  job_name: string;
  environment: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface JobRun {
  id: number;
  job_id: number;
  external_run_id: string | null;
  run_status:
    | "pending"
    | "running"
    | "success"
    | "failed"
    | "cancelled"
    | "timed_out";
  started_at: string | null;
  ended_at: string | null;
  error_message: string | null;
  run_url: string | null;
  raw_event: Record<string, unknown> | null;
  created_at: string;
}

export interface Incident {
  id: number;
  job_run_id: number;
  title: string;
  description: string;
  severity: "low" | "medium" | "high" | "critical";
  status:
    | "open"
    | "investigating"
    | "under_review"
    | "resolved"
    | "closed";
  created_at: string;
  updated_at: string;
}

export interface Investigation {
  id: number;
  incident_id: number;
  model_provider: string;
  model_name: string;
  investigation_status: string;
  prompt_version: string;
  result: Record<string, unknown> | null;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface HumanReview {
  id: number;
  incident_id: number;
  investigation_id: number;
  reviewer_identifier: string;
  decision: "accepted" | "rejected" | "needs_changes";
  feedback: string | null;
  reviewed_at: string;
}

export interface CreateHumanReview {
  incident_id: number;
  investigation_id: number;
  reviewer_identifier: string;
  decision: "accepted" | "rejected" | "needs_changes";
  feedback: string | null;
}

// --------------------------------------------------
// EVALUATIONS
// --------------------------------------------------

export interface DetectedIssue {
  code: string;
  name: string;
  dimension: string;
  severity: "critical" | "high" | "medium" | "low";
  description: string;
}

export interface EvaluationDimensionScores {
  evidence_traceability: number;
  technical_accuracy: number;
  evidence_consistency: number;
  impact_accuracy: number;
  resolution_quality: number;
  uncertainty_handling: number;
}

export interface Evaluation {
  evaluation_id: number;
  investigation_id: number;
  incident_id: number;

  evaluation_type: "manual" | "automated" | "human";
  evaluated_at: string;

  rubric_version: string;
  issue_catalog_version: string;

  dimension_scores: EvaluationDimensionScores;

  total_score: number;
  maximum_score: number;
  percentage: number;

  detected_issues: DetectedIssue[];

  has_critical_issues: boolean;

  evaluation_status: "completed" | "requires_review";
}

export interface CreateEvaluation {
  investigation_id: number;
  dimension_scores: EvaluationDimensionScores;
  issue_codes: string[];
}

// --------------------------------------------------
// JOBS
// --------------------------------------------------

export async function getAllJobs(): Promise<Job[]> {
  return apiGetAll<Job>("/api/v1/jobs/");
}

// --------------------------------------------------
// JOB RUNS
// --------------------------------------------------

export async function getJobRuns(jobId: number): Promise<JobRun[]> {
  return apiGetAll<JobRun>(`/api/v1/jobs/${jobId}/runs`);
}

// --------------------------------------------------
// INCIDENTS
// --------------------------------------------------

export async function getAllIncidents(): Promise<Incident[]> {
  return apiGetAll<Incident>("/api/v1/incidents/");
}

export async function getIncidentById(
  incidentId: number
): Promise<Incident> {
  return apiGet<Incident>(`/api/v1/incidents/${incidentId}`);
}

// --------------------------------------------------
// INVESTIGATIONS
// --------------------------------------------------

export async function getInvestigationsByIncident(
  incidentId: number
): Promise<Investigation[]> {
  return apiGet<Investigation[]>(
    `/api/v1/investigations/incident/${incidentId}`
  );
}

// --------------------------------------------------
// HUMAN REVIEWS
// --------------------------------------------------

export async function getHumanReviewsByIncident(
  incidentId: number
): Promise<HumanReview[]> {
  return apiGet<HumanReview[]>(
    `/api/v1/human-reviews/incident/${incidentId}`
  );
}

export async function createHumanReview(
  review: CreateHumanReview
): Promise<HumanReview> {
  return apiPost<HumanReview>(
    "/api/v1/human-reviews/",
    review
  );
}

// --------------------------------------------------
// EVALUATIONS
// --------------------------------------------------

export async function getAllEvaluations(): Promise<Evaluation[]> {
  return apiGetAll<Evaluation>("/api/v1/evaluations/");
}

export async function getEvaluationsByInvestigation(
  investigationId: number
): Promise<Evaluation[]> {
  return apiGet<Evaluation[]>(
    `/api/v1/evaluations/investigation/${investigationId}`
  );
}

export async function getEvaluationById(
  evaluationId: number
): Promise<Evaluation> {
  return apiGet<Evaluation>(
    `/api/v1/evaluations/${evaluationId}`
  );
}

export async function createAutomaticEvaluation(
  investigationId: number
): Promise<Evaluation> {
  return apiPost<Evaluation>(
    `/api/v1/evaluations/automatic/${investigationId}`,
    {}
  );
}

export async function createEvaluation(
  evaluation: CreateEvaluation
): Promise<Evaluation> {
  return apiPost<Evaluation>(
    "/api/v1/evaluations/",
    evaluation
  );
}

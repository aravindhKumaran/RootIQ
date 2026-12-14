# RootIQ – End-to-End Data Flow and Database Operations

## 1. Overview

RootIQ is an AI-powered production incident intelligence platform.

It monitors pipeline executions across platforms such as:

- Databricks
- Apache Airflow
- Azure Data Factory
- AWS Glue
- Kubernetes
- Other data engineering and application environments

When a pipeline fails, RootIQ collects execution metadata and logs, analyzes the failure, identifies potential root causes, and provides recommendations.

A developer reviews the AI findings, applies the appropriate fix, and verifies the resolution.

This document explains:

1. How the RootIQ workflow starts.
2. When each database table receives a record.
3. Which records are inserted versus updated.
4. How all eight database tables are related.
5. How the workflow handles successful and failed executions.

---

## 2. Database Tables

RootIQ initially uses eight core database tables.

| # | Table | Purpose |
|---|---|---|
| 1 | `jobs` | Stores registered pipeline definitions |
| 2 | `job_runs` | Stores individual pipeline executions |
| 3 | `incidents` | Stores detected production failures |
| 4 | `log_artifacts` | Stores references and metadata for collected logs |
| 5 | `investigations` | Stores AI investigation attempts and results |
| 6 | `evidence_items` | Stores supporting evidence used during investigations |
| 7 | `human_reviews` | Stores developer decisions and feedback |
| 8 | `resolutions` | Stores actual root causes and applied fixes |

All tables belong to the PostgreSQL schema:

`rootiq`

---

## 3. Complete End-to-End Workflow

```mermaid
flowchart TD
    A["External platform: Databricks / Airflow / ADF"] --> B["Discover or register pipeline"]

    B --> C["Check whether job exists"]
    C --> D["INSERT or UPDATE jobs"]

    D --> E["Pipeline execution starts"]
    E --> F["INSERT job_runs: running"]

    F --> G["Receive execution updates"]
    G --> H{"Execution outcome"}

    H -->|Running| I["UPDATE job_runs"]
    I --> G

    H -->|Success| J["UPDATE job_runs: success"]

    H -->|Failed| K["UPDATE job_runs: failed"]

    K --> L["INSERT incidents"]
    L --> M["Collect raw logs"]
    M --> N["Store files and INSERT log_artifacts"]

    N --> O["Process logs using Python"]
    O --> P["Start AI investigation"]
    P --> Q["INSERT investigations"]

    Q --> R["Extract supporting evidence"]
    R --> S["INSERT evidence_items"]

    S --> T["Developer reviews findings"]
    T --> U{"Review decision"}

    U -->|Needs changes| V["Collect additional evidence"]
    V --> P

    U -->|Rejected| W["INSERT human_reviews"]
    W --> V

    U -->|Accepted| X["INSERT human_reviews"]
    X --> Y["Apply fix and verify"]

    Y --> Z["INSERT or UPDATE resolutions"]
    Z --> AA["UPDATE incidents: resolved"]
```

The diagram represents the logical workflow. The actual implementation must also handle retries, duplicate events, failed investigations and out-of-order updates.

---

## 4. Detailed Example – Daily Customer Pipeline

Let's understand the complete process using a practical example.

### Pipeline details

Assume a company has a Databricks pipeline with these details:

| Property | Value |
|---|---|
| Job name | Daily Customer Pipeline |
| External Job ID | 987654 |
| Environment | Production |
| Schedule | Every day at 9 AM |
| Platform | Databricks |

On December 14, 2026, the pipeline starts and eventually fails because a Spark executor runs out of memory.

We will follow this execution through all eight tables.

---

## 5. Step-by-Step Database Operations

### Step 1 – Job Discovery and Registration

RootIQ discovers the pipeline through the Databricks API or a configured integration.

It checks whether the job already exists.

If it does not exist, RootIQ inserts a record into the `jobs` table.

**Table: `jobs`**

| id | external_job_id | job_name | environment | is_active |
|---:|---|---|---|---|
| 1 | 987654 | Daily Customer Pipeline | production | true |

Example SQL:

```sql
INSERT INTO rootiq.jobs (
    source_platform,
    external_job_id,
    job_name,
    environment,
    is_active
)
VALUES (
    'databricks',
    '987654',
    'Daily Customer Pipeline',
    'production',
    true
);
```

If the job already exists, RootIQ can update its configuration instead of creating another record.

**Important:**

The `jobs` table represents the pipeline definition, not individual executions.

A job is generally registered once and can have thousands of executions.

### Step 2 – Job Execution Starts

At 9 AM, Databricks starts the pipeline.

Databricks provides an execution identifier:

`456789`

RootIQ creates a new record in `job_runs`.

**Table: `job_runs`**

| id | job_id | external_run_id | run_status |
|---:|---:|---|---|
| 101 | 1 | 456789 | running |

Example SQL:

```sql
INSERT INTO rootiq.job_runs (
    job_id,
    external_run_id,
    run_status,
    started_at,
    raw_event
)
VALUES (
    1,
    '456789',
    'running',
    NOW(),
    '{"run_id": "456789", "state": "RUNNING"}'::jsonb
);
```

Relationship:

`job_runs.job_id = jobs.id`

This connects execution 101 to the Daily Customer Pipeline.

At this stage:

- `started_at` is populated.
- `ended_at` is NULL.
- `run_status` is `running`.

### Step 3 – Job Execution Fails

At 9:05 AM, Databricks reports:

```text
Run ID: 456789
Status: FAILED
Error: Executor lost
Reason: java.lang.OutOfMemoryError
```

RootIQ updates the existing `job_runs` record.

**Table: `job_runs`**

| id | job_id | external_run_id | run_status |
|---:|---:|---|---|
| 101 | 1 | 456789 | failed |

Example SQL:

```sql
UPDATE rootiq.job_runs
SET
    run_status = 'failed',
    ended_at = NOW(),
    error_message = 'Executor lost: java.lang.OutOfMemoryError',
    raw_event = '{"run_id": "456789", "state": "FAILED"}'::jsonb
WHERE id = 101;
```

**Important:**

We update the existing execution record.

We do not create another `jobs` or `job_runs` record.

### Step 4 – Incident Creation

RootIQ detects that execution 101 failed.

It creates a new incident.

**Table: `incidents`**

| id | job_run_id | title | severity | status |
|---:|---:|---|---|---|
| 501 | 101 | Daily Customer Pipeline failed | high | open |

Example SQL:

```sql
INSERT INTO rootiq.incidents (
    job_run_id,
    title,
    description,
    severity,
    status
)
VALUES (
    101,
    'Daily Customer Pipeline failed',
    'Pipeline execution failed due to Spark executor memory exhaustion.',
    'high',
    'open'
);
```

Relationship:

`incidents.job_run_id = job_runs.id`

The unique constraint on `job_run_id` prevents duplicate incidents for the same execution.

RootIQ generates the title, description and severity using normalized execution metadata and deterministic rules.

### Step 5 – Log Collection and Storage

RootIQ's platform adapter retrieves the available logs.

For this Databricks example:

- Driver logs
- Executor logs
- Event logs

The actual files are stored outside PostgreSQL.

Initially, RootIQ uses the local filesystem.

Example directory structure:

```text
storage/
└── incidents/
    └── 501/
        ├── driver.log
        ├── executor.log
        └── event.log
```

Each file gets a corresponding record in `log_artifacts`.

**Table: `log_artifacts`**

| id | incident_id | artifact_type | source_platform |
|---:|---:|---|---|
| 1 | 501 | driver_log | databricks |
| 2 | 501 | executor_log | databricks |
| 3 | 501 | event_log | databricks |

Example SQL:

```sql
INSERT INTO rootiq.log_artifacts (
    incident_id,
    artifact_type,
    source_platform,
    storage_backend,
    storage_path,
    content_type,
    size_bytes
)
VALUES (
    501,
    'driver_log',
    'databricks',
    'local',
    'storage/incidents/501/driver.log',
    'text/plain',
    20480
);
```

We create similar records for the executor and event logs.

**Important:**

PostgreSQL stores the file references and metadata, not the complete log contents.

Later, local storage can be replaced with Azure Blob Storage without redesigning the core log processing engine.

### Step 6 – AI Investigation

RootIQ processes the logs using deterministic Python logic.

The processing engine:

1. Parses log entries.
2. Identifies errors and warnings.
3. Groups related stack traces.
4. Removes duplicate messages.
5. Extracts relevant evidence.
6. Redacts sensitive information.
7. Prepares investigation context.

The curated evidence is sent to the configured AI provider.

For this example, RootIQ uses Gemini.

An investigation record is created.

**Table: `investigations`**

| id | incident_id | model_provider | investigation_status |
|---:|---:|---|---|
| 1001 | 501 | gemini | running |

Example SQL:

```sql
INSERT INTO rootiq.investigations (
    incident_id,
    model_provider,
    model_name,
    investigation_status,
    prompt_version,
    started_at
)
VALUES (
    501,
    'gemini',
    'configured-model-name',
    'running',
    'v1',
    NOW()
);
```

When Gemini returns its findings, RootIQ updates this record.

Example investigation result:

```json
{
  "root_cause": "Spark executor memory exhaustion",
  "confidence": 0.91,
  "recommendations": [
    "Increase executor memory",
    "Review partition sizing"
  ]
}
```

This structured response is stored in the `result` JSONB column.

**Why do we have a separate investigation table?**

The same incident can have multiple investigation attempts.

For example:

- Investigation 1001: Initial analysis using available logs.
- Investigation 1002: Additional analysis after collecting more executor logs.

We preserve each attempt instead of overwriting previous findings.

### Step 7 – Evidence Collection

The investigation should provide traceable evidence supporting its conclusions.

Suppose the AI investigation uses these lines from `executor.log`:

```text
Line 120: Starting Spark task
Line 121: Executor memory allocation started
Line 122: java.lang.OutOfMemoryError: Java heap space
Line 123: Executor lost
```

RootIQ creates an evidence record.

**Table: `evidence_items`**

| id | investigation_id | log_artifact_id | evidence_type | line_start | line_end |
|---:|---:|---:|---|---:|---:|
| 1 | 1001 | 2 | error | 122 | 123 |

Example SQL:

```sql
INSERT INTO rootiq.evidence_items (
    investigation_id,
    log_artifact_id,
    evidence_type,
    content,
    line_start,
    line_end
)
VALUES (
    1001,
    2,
    'error',
    'java.lang.OutOfMemoryError: Java heap space. Executor lost.',
    122,
    123
);
```

This allows developers to trace the AI's diagnosis back to the original log artifact and relevant lines.

**Why is `log_artifact_id` nullable?**

Not all evidence comes from logs.

Evidence may also come from:

- Job execution metadata.
- Runtime statistics.
- Configuration comparisons.
- Historical incident resolutions.

In those cases, `source_reference` can identify the origin without requiring a log artifact.

### Step 8 – Developer Review

The developer opens the RootIQ dashboard and reviews the investigation.

Suppose the developer agrees with the diagnosis.

RootIQ creates a record in `human_reviews`.

**Table: `human_reviews`**

| id | incident_id | investigation_id | decision |
|---:|---:|---:|---|
| 1 | 501 | 1001 | accepted |

Example SQL:

```sql
INSERT INTO rootiq.human_reviews (
    incident_id,
    investigation_id,
    reviewer_identifier,
    decision,
    feedback
)
VALUES (
    501,
    1001,
    'developer@example.com',
    'accepted',
    'Diagnosis matches the observed executor failure.'
);
```

Possible review decisions:

| Decision | Meaning |
|---|---|
| accepted | Developer agrees with the diagnosis |
| rejected | Developer disagrees with the diagnosis |
| needs_changes | More evidence or investigation is required |

**Important:**

Accepting an AI diagnosis does not automatically execute a production fix.

Approval of a diagnosis and authorization to perform remediation are separate actions.

### Step 9 – Resolution

The developer increases executor memory from 4 GB to 8 GB.

The pipeline is rerun successfully.

RootIQ records the actual root cause and fix.

**Table: `resolutions`**

| id | incident_id | verified |
|---:|---:|---|
| 1 | 501 | true |

Example SQL:

```sql
INSERT INTO rootiq.resolutions (
    incident_id,
    root_cause,
    fix_applied,
    verified,
    resolved_at
)
VALUES (
    501,
    'Spark executor memory exhaustion.',
    'Increased executor memory from 4 GB to 8 GB.',
    true,
    NOW()
);
```

The incident status is also updated.

**Table: `incidents`**

```sql
UPDATE rootiq.incidents
SET
    status = 'resolved',
    updated_at = NOW()
WHERE id = 501;
```

The verified resolution can later become part of RootIQ's historical knowledge base.

---

## 6. Complete Example – All Eight Tables

Here is the complete relationship using the example IDs.

| Table | Record ID | Related ID | Information |
|---|---:|---:|---|
| jobs | 1 | — | Daily Customer Pipeline |
| job_runs | 101 | job_id = 1 | Failed execution 456789 |
| incidents | 501 | job_run_id = 101 | Production failure |
| log_artifacts | 1, 2, 3 | incident_id = 501 | Driver, executor and event logs |
| investigations | 1001 | incident_id = 501 | Gemini investigation |
| evidence_items | 1 | investigation_id = 1001, log_artifact_id = 2 | Evidence from executor log |
| human_reviews | 1 | incident_id = 501, investigation_id = 1001 | Developer accepted diagnosis |
| resolutions | 1 | incident_id = 501 | Verified fix |

---

## 7. What Happens in Other Scenarios?

Not every pipeline execution fails.

RootIQ must handle successful executions, running executions and failed executions differently.

| Scenario | Database operation |
|---|---|
| New pipeline discovered | INSERT into `jobs` |
| Existing pipeline configuration changes | UPDATE `jobs` |
| Pipeline starts | INSERT into `job_runs` |
| Pipeline continues running | UPDATE `job_runs` |
| Pipeline succeeds | UPDATE `job_runs`; no incident |
| Pipeline fails | UPDATE `job_runs`; INSERT into `incidents` |
| Logs collected | INSERT into `log_artifacts` |
| AI investigation starts | INSERT into `investigations` |
| AI investigation completes | UPDATE `investigations` |
| New evidence extracted | INSERT into `evidence_items` |
| Developer reviews | INSERT into `human_reviews` |
| Fix documented | INSERT into `resolutions` |
| Fix verified or updated | UPDATE `resolutions` |
| Incident resolved | UPDATE `incidents` |

### Handling duplicate events

External platforms may send the same event multiple times.

RootIQ must implement idempotent ingestion.

For example:

- `jobs`: Unique external job identity.
- `job_runs`: Unique `(job_id, external_run_id)`.
- `incidents`: Unique `job_run_id`.

These constraints prevent duplicate records.

RootIQ must also validate state transitions so an old event cannot accidentally move a completed execution back to a running state.

---

## 8. Understanding the Three Architectural Layers

The eight tables can be grouped into three logical layers.

### Layer 1 – Execution Layer

Tables:

- `jobs`
- `job_runs`

Purpose:

- What pipeline exists?
- When did it execute?
- What happened during execution?
- Did it succeed or fail?

### Layer 2 – Intelligence Layer

Tables:

- `incidents`
- `log_artifacts`
- `investigations`
- `evidence_items`

Purpose:

- What failed?
- What logs were collected?
- What did the AI identify?
- What evidence supports the diagnosis?

### Layer 3 – Human Knowledge Layer

Tables:

- `human_reviews`
- `resolutions`

Purpose:

- Did the developer agree with the AI?
- What feedback did the developer provide?
- What actually fixed the problem?
- Was the fix verified?

---

## 9. Important Architectural Principles

1. **A Job is not a JobRun.** A job represents a pipeline definition; a job run represents one execution.

2. **Every execution must be recorded.** Successful, failed, cancelled and timed-out runs are all useful for historical analysis.

3. **Only failed executions generate incidents** in the initial design.

4. **Raw logs must be preserved.** Do not replace original logs with processed output.

5. **Python processes logs before AI analysis.** The LLM is an investigation engine, not a log processing engine.

6. **Every AI investigation attempt must be preserved.** Do not overwrite earlier investigation results.

7. **AI findings must be traceable to evidence.** Store the supporting log references and line numbers.

8. **Human review is essential.** AI recommendations should not directly modify production systems.

9. **A verified resolution is valuable knowledge.** Future investigations can use verified historical resolutions through RAG.

10. **Platform adapters must isolate platform-specific details.** Databricks driver and executor logs, Airflow task logs and Kubernetes container logs should all feed into the common RootIQ processing architecture.

---

## 10. Final Mental Model

Remember the following three questions:

| Layer | Main question |
|---|---|
| Execution | What ran, and what happened? |
| Intelligence | Why did it fail? |
| Human knowledge | What fixed it, and was it verified? |

The complete RootIQ lifecycle is:

**Discover Job → Execute Job → Detect Failure → Create Incident → Collect Logs → Process Evidence → AI Investigation → Human Review → Apply Fix → Verify Resolution → Build Historical Knowledge**

This is the foundation of RootIQ's database and application architecture.

**Implementation status:** Initial eight SQLAlchemy models have been created. The next step is to register them with Alembic, verify metadata detection, generate the first migration and create the tables in PostgreSQL.
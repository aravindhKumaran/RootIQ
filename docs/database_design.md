```mermaid
erDiagram
    JOBS ||--o{ JOB_RUNS : executes
    JOB_RUNS ||--o| INCIDENTS : generates
    INCIDENTS ||--o{ LOG_ARTIFACTS : contains
    INCIDENTS ||--o{ INVESTIGATIONS : investigated_by
    INVESTIGATIONS ||--o{ EVIDENCE_ITEMS : uses
    INCIDENTS ||--o{ HUMAN_REVIEWS : receives
    INVESTIGATIONS ||--o{ HUMAN_REVIEWS : reviewed_in
    INCIDENTS ||--o| RESOLUTIONS : resolved_by

    JOBS {
        bigint id PK
        varchar source_platform
        varchar external_job_id
        varchar job_name
        varchar environment
        boolean is_active
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }

    JOB_RUNS {
        bigint id PK
        bigint job_id FK
        varchar external_run_id
        varchar run_status
        timestamp started_at
        timestamp ended_at
        text error_message
        varchar run_url
        jsonb raw_event
        timestamp created_at
    }

    INCIDENTS {
        bigint id PK
        bigint job_run_id FK,UK
        varchar title
        varchar description
        varchar severity
        varchar status
        timestamp created_at
        timestamp updated_at
    }

    LOG_ARTIFACTS {
        bigint id PK
        bigint incident_id FK
        varchar artifact_type
        varchar storage_backend
        varchar storage_path
        varchar content_type
        bigint size_bytes
        varchar checksum_sha256
        timestamp collected_at
    }

    INVESTIGATIONS {
        bigint id PK
        bigint incident_id FK
        varchar model_provider
        varchar model_name
        varchar investigation_status
        varchar prompt_version
        jsonb result
        text error_message
        timestamp started_at
        timestamp completed_at
        timestamp created_at
    }

    EVIDENCE_ITEMS {
        bigint id PK
        bigint investigation_id FK
        bigint log_artifact_id FK
        varchar evidence_type
        text content
        integer line_start
        integer line_end
        jsonb source_reference
        timestamp created_at
    }

    HUMAN_REVIEWS {
        bigint id PK
        bigint incident_id FK
        bigint investigation_id FK
        varchar reviewer_identifier
        varchar decision
        text feedback
        timestamp reviewed_at
    }

    RESOLUTIONS {
        bigint id PK
        bigint incident_id FK,UK
        text root_cause
        text fix_applied
        boolean verified
        timestamp resolved_at
        timestamp created_at
    }
```
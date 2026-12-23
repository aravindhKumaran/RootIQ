# RootIQ
### AI-Powered Data Pipeline Incident Intelligence Platform

RootIQ is an AI-powered data pipeline incident intelligence platform designed to streamline failure investigation, root cause analysis, quality assessment, and resolution workflows across modern data engineering environments.

The platform combines structured incident management, evidence-driven AI investigations, automated investigation evaluation, and human-in-the-loop review to help data engineering teams understand pipeline failures and make informed resolution decisions.

RootIQ aims to reduce the manual effort involved in diagnosing data pipeline failures while improving the consistency, traceability, and reliability of investigation outcomes.


[<video src="docs/images/demo.mp4" controls width="100%">
</video>](https://github.com/user-attachments/assets/2431f7a1-65d8-492d-a9dd-9f3736b44265)

---

## 1. Platform Architecture

RootIQ follows a modular architecture that separates application interfaces, backend services, AI investigation capabilities, evaluation workflows, and persistent data management.

The architecture is designed to support extensibility, maintainability, and future integration with external data engineering platforms.

### High-Level Architecture

<!-- Replace with the actual architecture diagram -->
![RootIQ High-Level Architecture](docs/RootIQ_Architecture_1.png)

### Core Architectural Components

| Component | Responsibility |
|---|---|
| Frontend Application | Provides the operational interface for incident monitoring, investigation review, and evaluation management. |
| FastAPI Backend | Exposes REST APIs and coordinates application business logic. |
| Incident Management | Maintains incident records and associated failure information. |
| AI Investigation Engine | Uses LLMs to analyze available failure information and generate root cause findings and resolution recommendations. |
| Evaluation Engine | Assesses investigation quality using a structured evaluation rubric and detects potential quality issues. |
| Human Review Workflow | Enables reviewers to accept, reject, or request changes to AI-generated investigation results. |
| PostgreSQL Database | Persists incidents, investigations, evaluations, human reviews, and resolution records. |

The architecture currently supports the core incident investigation and review lifecycle. External platform integrations and automated orchestration are part of the planned development direction.

---

## 2. Platform Capabilities & Application Interface

RootIQ provides a centralized interface for monitoring incidents, examining AI-generated investigations, reviewing investigation quality, and managing human decisions.

### 2.1 Operational Dashboard

Provides a consolidated view of pipeline execution activity, incident distribution, and operational metrics.

<!-- Replace with actual Overview screenshot -->
![RootIQ Operational Dashboard](docs/images/overview_page.png)

![RootIQ Operational Dashboard](docs/images/overview_page_2.png)

### 2.2 Incident Management

Provides a centralized incident workspace containing failure information, incident details, investigation history, and associated review information.

<!-- Replace with actual Incidents screenshot -->
![RootIQ Incident Management](docs/images/incidents_page.png)

### 2.3 AI-Powered Investigation

The investigation engine analyzes available failure information and produces structured investigation results, including:

- Incident summary.
- Identified root cause.
- Key technical findings.
- Supporting evidence.
- Recommended resolution.
- Code-level analysis, where applicable.
- Alternative hypotheses and uncertainty considerations.

<!-- Replace with actual AI Investigation screenshot -->
<!-- ![RootIQ AI Investigation](docs/images/ai-investigation.png) -->

### 2.4 Human Review

RootIQ incorporates a human-in-the-loop review process to maintain oversight of AI-generated investigation results.

Reviewers can:

- Accept investigation results.
- Reject investigation results.
- Request changes.
- Provide review feedback.
- Access previous review decisions.

<!-- Replace with actual Human Review screenshot -->
<!-- ![RootIQ Human Review](docs/images/human-review.png) -->

### 2.5 Investigation Quality Evaluation

RootIQ includes an automated evaluation engine that assesses the quality of AI-generated investigations using a structured scoring framework.

The evaluation framework currently consists of six dimensions:

| Evaluation Dimension | Assessment Focus |
|---|---|
| Evidence Traceability | Whether investigation findings are supported by identifiable evidence. |
| Technical Accuracy | Whether the technical diagnosis is correct and reasonable. |
| Evidence Consistency | Whether conclusions are consistent with the available evidence. |
| Impact Accuracy | Whether the stated impact is supported by the available information. |
| Resolution Quality | Whether proposed resolutions are technically appropriate and actionable. |
| Uncertainty Handling | Whether assumptions, limitations, and uncertainty are communicated appropriately. |

Each dimension is scored from 0 to 3, resulting in a maximum evaluation score of 18.

The evaluation engine also identifies predefined quality issues and flags investigations requiring additional review.

<!-- Replace with actual Evaluations screenshot -->
![RootIQ Evaluation Dashboard](docs/images/evaluation_overview_page.png)

### 2.6 Evaluation Details

Individual evaluation records provide a detailed breakdown of the overall score, dimension-level scores, detected issues, and evaluation metadata.

This enables investigation results to be examined beyond a single aggregate quality score.

<!-- Replace with actual Evaluation Detail screenshot -->
<!-- ![RootIQ Evaluation Details](docs/images/evaluation-details.png) -->

---

## 3. End-to-End Investigation Workflow

RootIQ organizes the incident investigation lifecycle into a structured workflow that combines AI-driven analysis, automated quality assessment, and human oversight.

### Workflow Overview

```mermaid
flowchart TD
    A["Incident Registration"] --> B["Failure Information & Evidence"]
    B --> C["AI Investigation Engine"]
    C --> D["Structured Investigation Result"]
    D --> E["Automated Quality Evaluation"]
    E --> F{"Human Review"}
    F -->|Accepted| G["Resolution Tracking"]
    F -->|Rejected| H["Review Feedback"]
    F -->|Changes Requested| H
    H --> I["Further Investigation / Review"]
    I --> E
```

### Workflow Description

**1. Incident Registration**

An incident is registered in RootIQ with its associated failure information and execution context.

**2. Failure Information and Evidence**

Available failure details, error messages, and supporting information are organized for investigation.

**3. AI Investigation**

The investigation engine uses an LLM to analyze the available information and generate a structured root cause investigation.

**4. Automated Quality Evaluation**

The generated investigation is evaluated against RootIQ's predefined quality rubric. Scores and detected issues are persisted for subsequent analysis.

**5. Human Review**

A reviewer examines the investigation and its evaluation results before accepting, rejecting, or requesting changes.

**6. Resolution Tracking**

Review decisions and associated resolution information are maintained within the incident lifecycle.

The current implementation supports the core investigation, evaluation, and human review workflow. Fully automated external failure ingestion and orchestration are planned extensions.

---

## 4. Current Implementation & Development Direction

RootIQ is being developed incrementally, with an emphasis on establishing a reliable investigation foundation before introducing external integrations and autonomous capabilities.

### Implemented Capabilities

- Modular FastAPI backend architecture.
- Next.js and React-based frontend application.
- PostgreSQL-backed application persistence.
- Incident and job execution management.
- LLM-powered root cause investigation.
- Provider-agnostic LLM integration.
- Structured investigation output.
- Investigation history and persistence.
- Automated investigation quality evaluation.
- Six-dimensional evaluation rubric.
- Quality issue detection and evidence-reference validation.
- Human review and decision persistence.
- Evaluation history and detailed evaluation reports.
- Operational dashboard and investigation workspace.

### Planned Development

The next development phase focuses on evolving RootIQ into an externally integrated and eventually agentic incident intelligence platform.

- **External Platform Integration:** Connect Azure Databricks and Azure Data Factory to retrieve real execution information and failure details.
- **Realistic Failure and Log Collection:** Reproduce representative pipeline failures in controlled environments and collect actual execution logs and metadata.
- **Cloud Deployment:** Deploy RootIQ to Microsoft Azure with appropriate application hosting, database, storage, identity, and monitoring services.
- **Automated Orchestration:** Automate the end-to-end incident ingestion, evidence collection, investigation, evaluation, and review workflow.
- **Agentic AI:** Introduce specialized agents capable of gathering additional evidence, invoking controlled tools, evaluating hypotheses, and making bounded investigation decisions.
- **Prompt and Quality Optimization:** Establish repeatable experiments to measure prompt improvements, evaluation reliability, and investigation quality.

The long-term objective is to enable RootIQ to move beyond static failure analysis toward intelligent, evidence-driven incident investigation and controlled resolution workflows.

---

## 5. Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Data Visualization | Recharts |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| AI / LLM Integration | Google Gemini, Groq |
| Python Environment & Dependency Management | uv |
| Version Control | Git |

---

## Project Status

**Phase 1 – Core Platform Implementation:** Implemented

**Phase 2 – External Integration, Cloud Deployment & Agentic AI:** Planned / In Progress

RootIQ is an evolving engineering project focused on building a reliable and extensible AI-powered incident investigation platform for modern data engineering environments.

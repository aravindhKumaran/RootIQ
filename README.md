# RootIQ

**AI-Powered Production Incident Intelligence and Root Cause Analysis Platform**

RootIQ is an AI-assisted incident investigation platform designed to help engineering teams understand production job failures, analyze execution logs, identify probable root causes, and recommend corrective actions.

## Objectives

- Integrate with data platforms such as Databricks to collect job execution metadata and logs.
- Process and normalize logs using a platform-independent Python engine.
- Identify relevant errors, warnings, anomalies, and execution patterns.
- Perform historical incident analytics and failure correlation.
- Use AI to investigate incidents and generate evidence-backed recommendations.
- Support controlled retrieval of additional evidence during investigations.
- Capture human-verified root causes and resolutions.
- Build a historical knowledge base using Retrieval-Augmented Generation (RAG).

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Streamlit
- Ollama / LLM provider integrations
- pgvector
- Azure (planned deployment)

## Architecture

RootIQ follows a modular, layered architecture with separate components for platform integration, log processing, analytics, AI investigation, storage, and human review.

## Development Approach

The project is being developed locally first, with cloud portability as a core architectural principle. Azure deployment will be introduced after the primary application workflows are implemented and tested.

## Project Status

Currently in the initial development and foundation phase.
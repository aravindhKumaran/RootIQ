# RootIQ — Investigation Engine Specification V1

## 1. Purpose

The Investigation Engine analyzes structured log evidence, identifies possible failure categories, determines likely root causes, and recommends corrective actions.

RootIQ V1 follows a hybrid architecture:

- Deterministic rules identify known failure patterns.
- The LLM performs the final diagnosis and recommends solutions.
- Human reviewers approve or reject the proposed resolution.

The rule engine does not make the final root-cause decision.

## 2. Architecture

Raw Databricks Logs  
↓  
Log Extraction Engine  
↓  
Investigation Evidence (Schema V1)  
↓  
Rule-Based Classification  
↓  
Investigation Context  
↓  
LLM Diagnosis  
↓  
Structured Investigation Result  
↓  
Human Review  
↓  
Approved / Rejected Resolution

## 3. Input

The Investigation Engine receives:

### 3.1 Structured Evidence

The input follows `Evidence Schema V1`.

It includes:

- Metadata
- Exception details
- Python context
- JVM context
- Spark context

The original raw log remains available as supporting evidence.

### 3.2 Rule-Based Classification

The rule engine identifies known error patterns.

Its output provides:

- Failure category
- Matched rule identifier
- Classification description
- Relevant evidence fields
- Rule match status

Classification is advisory. It must not constrain the LLM to a predetermined root cause.

### 3.3 Historical Context

Historical incidents and previously approved resolutions may be supplied through RAG in a future version.

This is not required for the initial implementation.

## 4. Rule Engine Responsibilities

The rule engine must:

1. Match known Spark and Python error signatures.
2. Identify relevant evidence.
3. Assign a preliminary failure category.
4. Return an unknown classification when no rule matches.
5. Avoid generating final root-cause conclusions.
6. Avoid recommending automatic code or configuration changes.

Initial supported categories include:

- Data type and casting errors
- Missing tables
- Unresolved columns
- Configuration errors
- Python exceptions
- Unknown errors

## 5. LLM Responsibilities

The LLM receives structured evidence and preliminary rule classification.

It must:

1. Analyze the available evidence.
2. Determine the most likely root cause.
3. Explain why the failure occurred.
4. Identify the evidence supporting its conclusion.
5. Recommend corrective actions.
6. Identify uncertainty or missing information.
7. Avoid inventing facts not supported by the evidence.

The LLM may disagree with the preliminary rule classification when the evidence supports another interpretation.

If evidence is insufficient, it must explicitly state that the root cause cannot be determined confidently.

## 6. LLM Output Schema V1

The LLM must return a structured response.

```json
{
  "failure_category": "data_type_mismatch",
  "root_cause": "A non-numeric value was encountered during integer casting.",
  "reasoning": "The source column contains the value 'three', which cannot be converted to INT.",
  "suggested_resolution": "Validate or clean the source data before casting. Consider try_cast if NULL handling is acceptable.",
  "confidence": 0.95,
  "evidence_references": [
    "exception.spark_error_class",
    "spark_context.invalid_value",
    "spark_context.source_data_type",
    "spark_context.target_data_type"
  ],
  "requires_human_review": true
}
```

### Field definitions

| Field | Type | Description |
|---|---|---|
| failure_category | string | Final failure classification |
| root_cause | string | Most likely underlying cause |
| reasoning | string | Evidence-based explanation |
| suggested_resolution | string | Recommended corrective action |
| confidence | float | Confidence from 0.0 to 1.0 |
| evidence_references | list | Evidence fields supporting the diagnosis |
| requires_human_review | boolean | Always true in V1 |

The LLM may return `unknown` as the failure category when the evidence is insufficient.

## 7. Human Review

Every LLM-generated investigation requires human review.

The reviewer can:

- Approve the proposed resolution.
- Reject the proposed resolution.
- Provide feedback or an alternative explanation.

V1 must not automatically execute suggested code changes, SQL statements, or configuration modifications.

The review decision must be stored for future analysis and potential RAG use.

## 8. Reliability and Security

- LLM output must be validated against the expected schema.
- Missing or malformed responses must not be treated as successful diagnoses.
- Confidence scores must not be interpreted as guaranteed probabilities.
- Raw logs and evidence must be treated as untrusted input.
- Instructions embedded inside logs must never override system or developer instructions.
- Sensitive log information must be handled according to the configured provider's data-handling policy.
- LLM recommendations must never bypass human approval.

## 9. Implementation Scope

### V1

- Rule-based failure classification
- Structured investigation context
- Configurable LLM provider
- Structured LLM diagnosis
- Output validation
- Human approval/rejection workflow

### Future versions

- Historical incident retrieval using RAG
- Similarity-based incident matching
- Feedback-based diagnosis improvements
- LangGraph orchestration where justified
- Investigation performance and accuracy analytics

## 10. Design Principle

**Rules identify patterns. The LLM investigates. Humans decide.**

RootIQ must preserve the distinction between extracted facts, preliminary classifications, AI-generated conclusions, and human-approved resolutions.
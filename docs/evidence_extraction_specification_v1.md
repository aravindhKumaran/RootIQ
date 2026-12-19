# RootIQ — Evidence Extraction Specification

**Version:** 1.0  
**Status:** Draft  
**Scope:** Databricks driver stderr logs

---

## 1. Purpose

This document defines the initial evidence extraction specification for RootIQ.

RootIQ receives pipeline failure logs and extracts structured evidence that can later be used by the AI investigation component to diagnose failures and suggest solutions.

The specification is based on the analysis of five real Databricks driver stderr logs.

The objective is to define:

- What information should be extracted from logs.
- Where the information originates.
- Which fields are mandatory or conditional.
- How extracted evidence should be organised.
- What information must be preserved for further investigation.

This is an initial specification, not a complete catalogue of all possible Databricks failure patterns.

## 2. Design Principles

The evidence extraction process should follow these principles:

1. **Preserve raw logs:** Original log content must remain unchanged.
2. **Extract, don't interpret:** The parser should extract information without deciding the root cause.
3. **Support different exception types:** Python and Spark exceptions must both be supported.
4. **Handle missing evidence:** Not every log contains every evidence field.
5. **Preserve diagnostic context:** Complete Python tracebacks and JVM stacktraces should be retained.
6. **Keep extraction modular:** Failure-specific evidence should be extracted only when relevant.

## 3. Evidence Categories

### 3.1 Basic Log Metadata

| Field | Required | Purpose |
|---|---|---|
| `source_file` | Yes | Original log filename |
| `log_timestamp` | When available | Timestamp associated with the failure |
| `raw_log` | Yes | Complete original log content |

The raw log must be preserved without modification. Extracted evidence must never replace the original content.

### 3.2 Exception Evidence

| Field | Required | Purpose |
|---|---|---|
| `python_exception_type` | When identifiable | Python-facing exception class, such as `KeyError` or `AnalysisException` |
| `exception_message` | When identifiable | Complete exception message |
| `spark_error_class` | Conditional | Spark error class, such as `UNRESOLVED_COLUMN.WITH_SUGGESTION` |
| `sql_state` | Conditional | SQLSTATE associated with the Spark exception |

**Important:** `exception_type` and `spark_error_class` represent different pieces of information and must be extracted separately.

### 3.3 Python Traceback Evidence

| Field | Required | Purpose |
|---|---|---|
| `python_traceback` | Conditional | Complete Python traceback |
| `user_code_location` | Conditional | Notebook command, file, and line information |
| `triggering_statement` | Conditional | User-code statement that triggered the failure |

Example:

```python
df.select("customer_id").show()
```

The complete traceback should be preserved, while the user-code location and statement should be extracted separately when identifiable.

### 3.4 JVM Evidence

| Field | Required | Purpose |
|---|---|---|
| `jvm_exception_type` | Conditional | JVM exception class |
| `jvm_stacktrace` | Conditional | Complete JVM stacktrace |
| `jvm_relevant_frames` | Conditional | Selected diagnostic stacktrace frames |
| `jvm_caused_by` | Optional | Nested exception information |
| `jvm_suppressed` | Optional | Suppressed exception information |

For the initial implementation:

- Preserve the complete JVM stacktrace.
- Extract the JVM exception class.
- Extract relevant frames separately.
- Do not aggressively filter stacktrace frames.
- Extract `Caused by` and `Suppressed` information when present.

The complete stacktrace must remain available for AI investigation when additional context is required.

### 3.5 Spark Diagnostic Evidence

| Field | Required | Purpose |
|---|---|---|
| `query_plan` | Conditional | Logical or query plan when present |
| `missing_table` | Conditional | Missing table name |
| `missing_column` | Conditional | Missing column name |
| `suggested_columns` | Conditional | Columns suggested by Spark |
| `invalid_value` | Conditional | Value responsible for a conversion failure |
| `source_data_type` | Conditional | Original data type |
| `target_data_type` | Conditional | Requested data type |
| `configuration_key` | Conditional | Unavailable configuration key |

These fields should only be populated when the corresponding information is explicitly available in the log.

## 4. Proposed Evidence Structure

The following structure represents the initial organisation of extracted evidence.

```python
investigation_evidence = {
    "metadata": {
        "source_file": None,
        "log_timestamp": None,
        "raw_log": None
    },

    "exception": {
        "python_exception_type": None,
        "exception_message": None,
        "spark_error_class": None,
        "sql_state": None
    },

    "python_context": {
        "python_traceback": None,
        "user_code_location": None,
        "triggering_statement": None
    },

    "jvm_context": {
        "jvm_exception_type": None,
        "jvm_stacktrace": None,
        "jvm_relevant_frames": [],
        "jvm_caused_by": [],
        "jvm_suppressed": []
    },

    "spark_context": {
        "query_plan": None,
        "missing_table": None,
        "missing_column": None,
        "suggested_columns": [],
        "invalid_value": None,
        "source_data_type": None,
        "target_data_type": None,
        "configuration_key": None,
        "dataframe_context": None
    }
}
```

This is a proposed data structure. Its fields and organisation may be revised after validation against the five sample logs.

## 5. Evidence Extraction vs AI Investigation

Evidence extraction and AI investigation must remain separate responsibilities.

| Evidence Extraction | AI Investigation |
|---|---|
| Extracts `AnalysisException` | Determines the likely cause of the failure |
| Extracts missing column `customer_id` | Explains why the column is unavailable |
| Extracts invalid value `three` | Recommends how to handle malformed values |
| Extracts unavailable configuration key | Explains the configuration access limitation |
| Preserves Python traceback | Uses traceback to understand execution context |
| Preserves JVM stacktrace | Uses JVM details for deeper diagnosis |

The parser is responsible for extracting factual information from logs.

The AI investigation component is responsible for analysing the evidence, identifying probable causes, and generating recommendations.

## 6. Initial Observations from Five Sample Logs

The following patterns were observed during the initial analysis.

| Evidence | KeyError | Missing Table | Cast Failure | Unresolved Column | Config Error |
|---|---|---|---|---|---|
| Python traceback | Yes | Yes | Yes | Yes | Yes |
| JVM stacktrace | No | Yes | Yes | Yes | Yes |
| Spark error class | No | Yes | Yes | Yes | Yes |
| SQLSTATE | No | Yes | Yes | Yes | Yes |
| Query/logical plan | No | Yes | No | Yes | No |
| `Caused by` | No | No | No | No | No |
| `Suppressed` | No | No | No | No | No |

### Observed Failure Types

1. **KeyError:** Python dictionary/key access failure.
2. **TABLE_OR_VIEW_NOT_FOUND:** Spark SQL cannot resolve a table.
3. **CAST_INVALID_INPUT:** Spark cannot convert a malformed value.
4. **UNRESOLVED_COLUMN.WITH_SUGGESTION:** Spark cannot resolve a requested column.
5. **CONFIG_NOT_AVAILABLE.WITHOUT_SUGGESTION:** Spark Connect rejects access to a configuration.

These five examples demonstrate that similar exception classes can represent different failure scenarios. Therefore, exception type alone is insufficient for diagnosis.

## 7. Initial Implementation Guidelines

The first parser implementation should:

1. Accept raw Databricks stderr log content.
2. Preserve the complete original log.
3. Identify timestamps and exception boundaries.
4. Extract the primary exception type and message.
5. Extract Spark error class and SQLSTATE when available.
6. Identify and preserve Python traceback sections.
7. Identify and preserve JVM stacktrace sections.
8. Extract relevant JVM exception information and frames.
9. Extract query-plan information when present.
10. Extract failure-specific diagnostic details when identifiable.
11. Return structured evidence using the proposed evidence structure.
12. Handle missing evidence without failing the entire extraction process.

The parser should be tested against all five sample logs.

## 8. Scope and Limitations

This specification is based on five real Databricks driver stderr logs.

It does not establish that:

- Every Databricks failure contains a Python traceback.
- Every Spark exception contains a JVM stacktrace.
- Every failure provides a query plan.
- All JVM stacktraces follow the same structure.
- All failure types can be identified using the current fields.

Additional failure scenarios should be collected and analysed as RootIQ evolves.

The initial implementation will focus on Databricks stderr logs. Stdout analysis can be introduced later if additional diagnostic information is required.

## 9. Next Steps

Before implementing the parser:

1. Validate the proposed evidence structure against all five sample logs.
2. Identify missing or unnecessary fields.
3. Finalise the initial evidence structure.
4. Implement extraction incrementally.
5. Test the parser against all five logs.
6. Review extraction accuracy and refine the implementation.

---

**Document Status:** Draft — Pending validation against sample logs.

**Project:** RootIQ — Databricks Pipeline Incident Investigation Assistant
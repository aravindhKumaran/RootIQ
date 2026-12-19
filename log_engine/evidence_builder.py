
from log_engine.ingestion import extract_log_timestamp
from log_engine.section_extractor import (
    split_log_sections,
    extract_query_plan
)
from log_engine.extract_exception import (
    structure_exception,
    extract_missing_table,
    extract_missing_column,
    extract_suggested_columns,
    extract_invalid_value,
    extract_source_data_type,
    extract_target_data_type,
    extract_configuration_key
)
from log_engine.extract_python_context import (
    extract_python_traceback,
    extract_user_code_location,
    extract_triggering_statement,
    extract_dataframe_context
)
from log_engine.extract_jvm_context import extract_jvm_exception_type


def build_investigation_evidence(
    raw_log: str,
    source_file: str | None = None
) -> dict:
    """
    Build structured investigation evidence from a raw stderr log.

    Combines the existing log extraction functions into
    the Evidence Schema V1 structure.
    """

    sections = split_log_sections(raw_log)

    exception = structure_exception(
        sections["python_section"]
    )

    python_traceback = extract_python_traceback(
        sections["python_section"]
    )

    user_location = (
        extract_user_code_location(python_traceback)
        if python_traceback else None
    )

    triggering_statement = (
        extract_triggering_statement(
            python_traceback,
            user_location
        )
        if python_traceback and user_location else None
    )

    exception_message = exception["exception_message"]

    return {
        "metadata": {
            "source_file": source_file,
            "log_timestamp": extract_log_timestamp(raw_log),
            "raw_log": raw_log
        },
        "exception": exception,
        "python_context": {
            "python_traceback": python_traceback,
            "user_code_location": user_location,
            "triggering_statement": triggering_statement
        },
        "jvm_context": {
            "jvm_exception_type": extract_jvm_exception_type(
                sections["jvm_section"]
            ),
            "jvm_stacktrace": sections["jvm_section"],
            "jvm_relevant_frames": [],
            "jvm_caused_by": [],
            "jvm_suppressed": []
        },
        "spark_context": {
            "query_plan": extract_query_plan(
                sections["python_section"]
            ),
            "missing_table": extract_missing_table(
                exception_message
            ),
            "missing_column": extract_missing_column(
                exception_message
            ),
            "suggested_columns": extract_suggested_columns(
                exception_message
            ),
            "invalid_value": extract_invalid_value(
                exception_message
            ),
            "source_data_type": extract_source_data_type(
                exception_message
            ),
            "target_data_type": extract_target_data_type(
                exception_message
            ),
            "configuration_key": extract_configuration_key(
                exception_message
            ),
            "dataframe_context": extract_dataframe_context(
                sections["python_section"]
            )
        }
    }

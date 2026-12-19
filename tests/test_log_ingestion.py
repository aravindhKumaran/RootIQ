
from pathlib import Path
import json


from log_engine.ingestion import read_log_file, extract_log_timestamp

from log_engine.extract_jvm_context import extract_jvm_exception_type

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


log_folder = Path("storage/raw_logs")

log_files = [
    "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
    "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt",
    "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
    "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
    "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
]

expected_exceptions = {
    "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt":
        "NumberFormatException",

    "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt":
        "KeyError",

    "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt":
        "AnalysisException",

    "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt":
        "AnalysisException",

    "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt":
        "AnalysisException",
}

def preview_lines(content: str | None, limit: int = 5) -> str | None:
    if not content:
        return None

    lines = content.splitlines()

    preview = lines[:limit]

    if len(lines) > limit:
        preview.append("... (remaining lines omitted)")

    return "\n".join(preview)

all_investigation_evidence = {}

for file_name in log_files:

    # 1. Read the raw log
    raw_log = read_log_file(str(log_folder / file_name))
    

    # 2. Split Python and JVM sections
    sections = split_log_sections(raw_log)

    # 3. Extract exception information
    exception = structure_exception(
        sections["python_section"]
    )
    
    expected_exception = expected_exceptions[file_name]

    assert exception["python_exception_type"].endswith(
        expected_exception
    ), (
        f"Unexpected exception type in {file_name}: "
        f"{exception['python_exception_type']}"
    )
        
    log_timestamp = extract_log_timestamp(raw_log)
    
    assert log_timestamp is not None, (
    f"Log timestamp missing in {file_name}"
)

    jvm_exception_type = extract_jvm_exception_type(
        sections["jvm_section"]
    )

    missing_table = extract_missing_table(
        exception["exception_message"]
    )

    missing_column = extract_missing_column(
        exception["exception_message"]
    )

    suggested_columns = extract_suggested_columns(
        exception["exception_message"]
    )

    invalid_value = extract_invalid_value(
        exception["exception_message"]
    )
    
    
    source_data_type = extract_source_data_type(
    exception["exception_message"]
    )

    target_data_type = extract_target_data_type(
        exception["exception_message"]
    )

    configuration_key = extract_configuration_key(
        exception["exception_message"]
    )


    # 4. Extract Python traceback and context
    python_traceback = extract_python_traceback(
        sections["python_section"]
    )
    

    user_location = (
        extract_user_code_location(python_traceback)
        if python_traceback
        else None
    )

    triggering_statement = (
        extract_triggering_statement(
            python_traceback,
            user_location
        )
        if python_traceback and user_location
        else None
    )

    dataframe_context = extract_dataframe_context(
        sections["python_section"]
    )

    # 5. Extract Spark query plan
    query_plan = extract_query_plan(
        sections["python_section"]
    )

    # 6. Build consolidated investigation evidence
    investigation_evidence = {
        "metadata": {
            "source_file": file_name,
            "log_timestamp": log_timestamp,
            "raw_log": raw_log
        },

        "exception": {
            **exception
        },

        "python_context": {
            "python_traceback": python_traceback,
            "user_code_location": user_location,
            "triggering_statement": triggering_statement
        },

        "jvm_context": {
            "jvm_exception_type": jvm_exception_type,
            "jvm_stacktrace": sections["jvm_section"],
            "jvm_relevant_frames": [],
            "jvm_caused_by": [],
            "jvm_suppressed": []
        },

        "spark_context": {
            "query_plan": query_plan,
            "missing_table": missing_table,
            "missing_column": missing_column,
            "suggested_columns": suggested_columns,
            "invalid_value": invalid_value,
            "source_data_type": source_data_type,
            "target_data_type": target_data_type,
            "configuration_key": configuration_key,
            "dataframe_context": dataframe_context
        }
    }

    # 7. Display consolidated evidence
    print("\n" + "=" * 80)
    print(f"INVESTIGATION EVIDENCE: {file_name}")
    print("=" * 80)

    all_investigation_evidence[file_name] = investigation_evidence
    

output_path = Path("storage/investigation_evidence.json")

output_path.parent.mkdir(parents=True, exist_ok=True)

output_path.write_text(
    json.dumps(
        all_investigation_evidence,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print(f"\nInvestigation evidence saved to: {output_path}")

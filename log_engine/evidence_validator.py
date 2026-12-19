REQUIRED_SECTIONS = {
    "metadata": [
        "source_file",
        "log_timestamp",
        "raw_log",
    ],
    "exception": [
        "python_exception_type",
        "exception_message",
        "spark_error_class",
        "sql_state",
    ],
    "python_context": [
        "python_traceback",
        "user_code_location",
        "triggering_statement",
    ],
    "jvm_context": [
        "jvm_exception_type",
        "jvm_stacktrace",
        "jvm_relevant_frames",
        "jvm_caused_by",
        "jvm_suppressed",
    ],
    "spark_context": [
        "query_plan",
        "missing_table",
        "missing_column",
        "suggested_columns",
        "invalid_value",
        "source_data_type",
        "target_data_type",
        "configuration_key",
        "dataframe_context",
    ],
}


EXPECTED_TYPES = {
    "metadata": {
        "source_file": (str, type(None)),
        "log_timestamp": (str, type(None)),
        "raw_log": (str, type(None)),
    },
    "exception": {
        "python_exception_type": (str, type(None)),
        "exception_message": (str, type(None)),
        "spark_error_class": (str, type(None)),
        "sql_state": (str, type(None)),
    },
    "python_context": {
        "python_traceback": (str, type(None)),
        "user_code_location": (dict, type(None)),
        "triggering_statement": (str, type(None)),
    },
    "jvm_context": {
        "jvm_exception_type": (str, type(None)),
        "jvm_stacktrace": (str, type(None)),
        "jvm_relevant_frames": list,
        "jvm_caused_by": list,
        "jvm_suppressed": list,
    },
    "spark_context": {
        "query_plan": (str, type(None)),
        "missing_table": (str, type(None)),
        "missing_column": (str, type(None)),
        "suggested_columns": list,
        "invalid_value": (str, type(None)),
        "source_data_type": (str, type(None)),
        "target_data_type": (str, type(None)),
        "configuration_key": (str, type(None)),
        "dataframe_context": (str, type(None)),
    },
}

def validate_evidence_structure(evidence: dict) -> tuple[bool, list[str]]:
    """
    Validate the structure and data types of Evidence Schema V1.
    """

    errors = []

    for section, required_fields in REQUIRED_SECTIONS.items():

        if section not in evidence:
            errors.append(f"Missing section: {section}")
            continue

        section_data = evidence[section]

        if not isinstance(section_data, dict):
            errors.append(f"Section '{section}' must be a dictionary")
            continue

        for field in required_fields:

            if field not in section_data:
                errors.append(
                    f"Missing field: {section}.{field}"
                )
                continue

            expected_type = EXPECTED_TYPES[section][field]
            actual_value = section_data[field]

            if not isinstance(actual_value, expected_type):
                errors.append(
                    f"Invalid type for {section}.{field}: "
                    f"expected {expected_type}, "
                    f"got {type(actual_value).__name__}"
                )

    return len(errors) == 0, errors
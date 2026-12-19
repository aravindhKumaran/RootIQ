from log_engine.evidence_validator import validate_evidence_structure


def test_valid_evidence_structure():
    evidence = {
        "metadata": {
            "source_file": "test.txt",
            "log_timestamp": None,
            "raw_log": "sample log",
        },
        "exception": {
            "python_exception_type": "KeyError",
            "exception_message": "customer_email",
            "spark_error_class": None,
            "sql_state": None,
        },
        "python_context": {
            "python_traceback": "sample traceback",
            "user_code_location": None,
            "triggering_statement": None,
        },
        "jvm_context": {
            "jvm_exception_type": None,
            "jvm_stacktrace": None,
            "jvm_relevant_frames": [],
            "jvm_caused_by": [],
            "jvm_suppressed": [],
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
            "dataframe_context": None,
        },
    }

    is_valid, errors = validate_evidence_structure(evidence)

    assert is_valid is True
    assert errors == []


def test_missing_required_field():
    evidence = {
        "metadata": {
            "source_file": "test.txt",
            "log_timestamp": None,
        }
    }

    is_valid, errors = validate_evidence_structure(evidence)

    assert is_valid is False
    assert "Missing field: metadata.raw_log" in errors
    assert "Missing section: exception" in errors
    
    
    
def test_invalid_field_type():
    evidence = {
        "metadata": {
            "source_file": "test.txt",
            "log_timestamp": None,
            "raw_log": "sample log",
        },
        "exception": {
            "python_exception_type": "KeyError",
            "exception_message": "customer_email",
            "spark_error_class": None,
            "sql_state": None,
        },
        "python_context": {
            "python_traceback": "sample traceback",
            "user_code_location": None,
            "triggering_statement": None,
        },
        "jvm_context": {
            "jvm_exception_type": None,
            "jvm_stacktrace": None,
            "jvm_relevant_frames": [],
            "jvm_caused_by": [],
            "jvm_suppressed": [],
        },
        "spark_context": {
            "query_plan": None,
            "missing_table": None,
            "missing_column": None,
            "suggested_columns": "order_id",
            "invalid_value": None,
            "source_data_type": None,
            "target_data_type": None,
            "configuration_key": None,
            "dataframe_context": None,
        },
    }

    is_valid, errors = validate_evidence_structure(evidence)

    assert is_valid is False
    assert any(
        "spark_context.suggested_columns" in error
        for error in errors
    )
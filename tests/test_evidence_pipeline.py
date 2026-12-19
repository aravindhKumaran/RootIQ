
import pytest

from log_engine.ingestion import read_log_file
from log_engine.evidence_builder import build_investigation_evidence


@pytest.mark.parametrize(
    "file_name",
    [
        "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
        "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt",
        "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
        "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
        "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
    ]
)
def test_evidence_pipeline_structure(log_fixture_dir, file_name):
    raw_log = read_log_file(str(log_fixture_dir / file_name))

    evidence = build_investigation_evidence(
        raw_log=raw_log,
        source_file=file_name
    )

    expected_sections = {
        "metadata",
        "exception",
        "python_context",
        "jvm_context",
        "spark_context"
    }

    assert set(evidence.keys()) == expected_sections

    assert evidence["metadata"]["source_file"] == file_name
    assert evidence["metadata"]["log_timestamp"] is not None
    assert evidence["metadata"]["raw_log"] == raw_log

    assert evidence["exception"]["python_exception_type"] is not None
    assert evidence["exception"]["exception_message"] is not None

    assert evidence["python_context"]["python_traceback"] is not None
    assert evidence["python_context"]["user_code_location"] is not None
    assert evidence["python_context"]["triggering_statement"] is not None

    assert isinstance(evidence["jvm_context"]["jvm_relevant_frames"], list)
    assert isinstance(evidence["jvm_context"]["jvm_caused_by"], list)
    assert isinstance(evidence["jvm_context"]["jvm_suppressed"], list)


    # Validate Evidence Schema V1 fields

    assert set(evidence["metadata"].keys()) == {
        "source_file",
        "log_timestamp",
        "raw_log"
    }

    assert set(evidence["exception"].keys()) == {
        "python_exception_type",
        "exception_message",
        "spark_error_class",
        "sql_state"
    }

    assert set(evidence["python_context"].keys()) == {
        "python_traceback",
        "user_code_location",
        "triggering_statement"
    }

    assert set(evidence["jvm_context"].keys()) == {
        "jvm_exception_type",
        "jvm_stacktrace",
        "jvm_relevant_frames",
        "jvm_caused_by",
        "jvm_suppressed"
    }

    assert set(evidence["spark_context"].keys()) == {
        "query_plan",
        "missing_table",
        "missing_column",
        "suggested_columns",
        "invalid_value",
        "source_data_type",
        "target_data_type",
        "configuration_key",
        "dataframe_context"
    }
    
    
    

def test_cast_failure_evidence(log_fixture_dir):
    file_name = "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt"

    raw_log = read_log_file(str(log_fixture_dir / file_name))

    evidence = build_investigation_evidence(
        raw_log=raw_log,
        source_file=file_name
    )

    assert evidence["exception"]["spark_error_class"] == "CAST_INVALID_INPUT"
    assert evidence["exception"]["sql_state"] == "22018"

    assert evidence["spark_context"]["invalid_value"] == "three"
    assert evidence["spark_context"]["source_data_type"] == "STRING"
    assert evidence["spark_context"]["target_data_type"] == "INT"

    assert evidence["python_context"]["user_code_location"]["line_number"] == 23



def test_missing_table_evidence(log_fixture_dir):
    file_name = "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt"

    raw_log = read_log_file(str(log_fixture_dir / file_name))

    evidence = build_investigation_evidence(
        raw_log=raw_log,
        source_file=file_name
    )

    assert evidence["exception"]["spark_error_class"] == "TABLE_OR_VIEW_NOT_FOUND"
    assert evidence["exception"]["sql_state"] == "42P01"

    assert (
        evidence["spark_context"]["missing_table"]
        == "rootiq_orders_source_that_does_not_exist"
    )

    assert evidence["spark_context"]["query_plan"] is not None

    assert evidence["python_context"]["user_code_location"]["line_number"] == 5



def test_unresolved_column_evidence(log_fixture_dir):
    file_name = "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt"

    raw_log = read_log_file(str(log_fixture_dir / file_name))

    evidence = build_investigation_evidence(
        raw_log=raw_log,
        source_file=file_name
    )

    assert (
        evidence["exception"]["spark_error_class"]
        == "UNRESOLVED_COLUMN.WITH_SUGGESTION"
    )
    assert evidence["exception"]["sql_state"] == "42703"

    assert evidence["spark_context"]["missing_column"] == "customer_id"

    assert evidence["spark_context"]["suggested_columns"] == [
        "order_id",
        "product"
    ]

    assert evidence["spark_context"]["query_plan"] is not None

    assert evidence["python_context"]["user_code_location"]["line_number"] == 9



def test_configuration_error_evidence(log_fixture_dir):
    file_name = "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt"

    raw_log = read_log_file(str(log_fixture_dir / file_name))

    evidence = build_investigation_evidence(
        raw_log=raw_log,
        source_file=file_name
    )

    assert (
        evidence["exception"]["spark_error_class"]
        == "CONFIG_NOT_AVAILABLE.WITHOUT_SUGGESTION"
    )
    assert evidence["exception"]["sql_state"] == "42K0I"

    assert (
        evidence["spark_context"]["configuration_key"]
        == "spark.databricks.clusterUsageTags.clusterAllTags"
    )

    assert (
        evidence["jvm_context"]["jvm_exception_type"]
        == "org.apache.spark.sql.AnalysisException"
    )

    assert evidence["python_context"]["user_code_location"]["line_number"] == 2



def test_python_only_error_evidence(log_fixture_dir):
    file_name = "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt"

    raw_log = read_log_file(str(log_fixture_dir / file_name))

    evidence = build_investigation_evidence(
        raw_log=raw_log,
        source_file=file_name
    )

    assert evidence["exception"]["python_exception_type"] == "KeyError"
    assert evidence["exception"]["exception_message"] == "'customer_email'"

    assert evidence["exception"]["spark_error_class"] is None
    assert evidence["exception"]["sql_state"] is None

    assert evidence["jvm_context"]["jvm_exception_type"] is None
    assert evidence["jvm_context"]["jvm_stacktrace"] is None

    assert evidence["python_context"]["user_code_location"]["line_number"] == 12

    assert (
        evidence["python_context"]["triggering_statement"]
        == 'customer_email = order["customer_email"]'
    )

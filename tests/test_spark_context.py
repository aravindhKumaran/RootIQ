
import pytest

from log_engine.ingestion import read_log_file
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
from log_engine.extract_python_context import extract_dataframe_context


def get_log_evidence(log_fixture_dir, file_name):
    raw_log = read_log_file(str(log_fixture_dir / file_name))
    sections = split_log_sections(raw_log)
    exception = structure_exception(sections["python_section"])

    return raw_log, sections, exception


def test_extract_missing_table(log_fixture_dir):
    _, _, exception = get_log_evidence(
        log_fixture_dir,
        "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt"
    )

    assert extract_missing_table(
        exception["exception_message"]
    ) == "rootiq_orders_source_that_does_not_exist"


def test_extract_missing_column_and_suggestions(log_fixture_dir):
    _, _, exception = get_log_evidence(
        log_fixture_dir,
        "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt"
    )

    message = exception["exception_message"]

    assert extract_missing_column(message) == "customer_id"

    assert extract_suggested_columns(message) == [
        "order_id",
        "product"
    ]


def test_extract_invalid_cast_details(log_fixture_dir):
    _, _, exception = get_log_evidence(
        log_fixture_dir,
        "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt"
    )

    message = exception["exception_message"]

    assert extract_invalid_value(message) == "three"
    assert extract_source_data_type(message) == "STRING"
    assert extract_target_data_type(message) == "INT"


def test_extract_configuration_key(log_fixture_dir):
    _, _, exception = get_log_evidence(
        log_fixture_dir,
        "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt"
    )

    assert extract_configuration_key(
        exception["exception_message"]
    ) == "spark.databricks.clusterUsageTags.clusterAllTags"


@pytest.mark.parametrize(
    "file_name, expected_present",
    [
        (
            "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
            True
        ),
        (
            "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
            True
        ),
        (
            "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
            False
        ),
        (
            "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt",
            False
        ),
        (
            "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
            False
        ),
    ]
)
def test_extract_query_plan(
    log_fixture_dir,
    file_name,
    expected_present
):
    _, sections, _ = get_log_evidence(
        log_fixture_dir,
        file_name
    )

    query_plan = extract_query_plan(
        sections["python_section"]
    )

    assert (query_plan is not None) == expected_present


def test_extract_dataframe_context(log_fixture_dir):
    _, sections, _ = get_log_evidence(
        log_fixture_dir,
        "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt"
    )

    dataframe_context = extract_dataframe_context(
        sections["python_section"]
    )

    assert dataframe_context is not None
    assert '"cast" was called from' in dataframe_context
    assert "line 20 in cell [3]" in dataframe_context

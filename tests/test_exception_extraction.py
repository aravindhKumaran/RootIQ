
import pytest

from log_engine.ingestion import read_log_file
from log_engine.section_extractor import split_log_sections
from log_engine.extract_exception import structure_exception


@pytest.mark.parametrize(
    "file_name, expected_exception",
    [
        (
            "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
            "NumberFormatException"
        ),
        (
            "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt",
            "KeyError"
        ),
        (
            "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
            "AnalysisException"
        ),
        (
            "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
            "AnalysisException"
        ),
        (
            "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
            "AnalysisException"
        ),
    ]
)
def test_extract_python_exception(
    log_fixture_dir,
    file_name,
    expected_exception
):
    raw_log = read_log_file(str(log_fixture_dir / file_name))

    sections = split_log_sections(raw_log)

    exception = structure_exception(sections["python_section"])

    assert exception["python_exception_type"].endswith(
        expected_exception
    )


@pytest.mark.parametrize(
    "file_name, expected_error_class, expected_sql_state",
    [
        (
            "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
            "CAST_INVALID_INPUT",
            "22018"
        ),
        (
            "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
            "TABLE_OR_VIEW_NOT_FOUND",
            "42P01"
        ),
        (
            "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
            "UNRESOLVED_COLUMN.WITH_SUGGESTION",
            "42703"
        ),
        (
            "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
            "CONFIG_NOT_AVAILABLE.WITHOUT_SUGGESTION",
            "42K0I"
        ),
    ]
)
def test_extract_spark_error_details(
    log_fixture_dir,
    file_name,
    expected_error_class,
    expected_sql_state
):
    raw_log = read_log_file(str(log_fixture_dir / file_name))

    sections = split_log_sections(raw_log)

    exception = structure_exception(sections["python_section"])

    assert exception["spark_error_class"] == expected_error_class
    assert exception["sql_state"] == expected_sql_state

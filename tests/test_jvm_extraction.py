import pytest

from log_engine.ingestion import read_log_file
from log_engine.section_extractor import split_log_sections
from log_engine.extract_jvm_context import extract_jvm_exception_type


@pytest.mark.parametrize(
    "file_name, expected_jvm_exception",
    [
        (
            "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
            "org.apache.spark.SparkNumberFormatException"
        ),
        (
            "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
            "org.apache.spark.sql.catalyst.ExtendedAnalysisException"
        ),
        (
            "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
            "org.apache.spark.sql.catalyst.ExtendedAnalysisException"
        ),
        (
            "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
            "org.apache.spark.sql.AnalysisException"
        ),
        (
            "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt",
            None
        ),
    ]
)
def test_extract_jvm_exception_type(
    log_fixture_dir,
    file_name,
    expected_jvm_exception
):
    raw_log = read_log_file(str(log_fixture_dir / file_name))

    sections = split_log_sections(raw_log)

    jvm_exception = extract_jvm_exception_type(
        sections["jvm_section"]
    )

    assert jvm_exception == expected_jvm_exception
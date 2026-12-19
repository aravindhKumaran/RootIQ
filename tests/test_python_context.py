
import pytest

from log_engine.ingestion import read_log_file
from log_engine.section_extractor import split_log_sections
from log_engine.extract_python_context import (
    extract_python_traceback,
    extract_user_code_location,
    extract_triggering_statement,
)


@pytest.mark.parametrize(
    "file_name, expected_line, expected_statement",
    [
        (
            "cast_failure_driver-logs-stderr-1217-121245-w7khlasl-v2n.txt",
            23,
            "result_df.show()"
        ),
        (
            "key_error_driver-logs-stderr-1217-121003-30cd21zk-v2n.txt",
            12,
            'customer_email = order["customer_email"]'
        ),
        (
            "missing_table_driver-logs-stderr-1217-121133-6q3g8zyr-v2n.txt",
            5,
            "missing_table_df = spark.sql("
        ),
        (
            "driver-logs-stderr-1215-054900-zfj8598o-v2n.txt",
            9,
            'df.select("customer_id").show()'
        ),
        (
            "jvm_context_driver-logs-stderr-1217-124112-rn362iin-v2n.txt",
            2,
            'print("Execution mode:"'
        ),
    ]
)
def test_extract_python_context(
    log_fixture_dir,
    file_name,
    expected_line,
    expected_statement
):
    raw_log = read_log_file(str(log_fixture_dir / file_name))

    sections = split_log_sections(raw_log)

    python_traceback = extract_python_traceback(
        sections["python_section"]
    )

    assert python_traceback is not None

    user_location = extract_user_code_location(
        python_traceback
    )

    assert user_location is not None
    assert user_location["line_number"] == expected_line

    triggering_statement = extract_triggering_statement(
        python_traceback,
        user_location
    )

    assert triggering_statement is not None
    assert expected_statement in triggering_statement

import pytest

from log_engine.ingestion import (
    read_log_file,
    extract_log_timestamp
)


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
def test_extract_log_timestamp(log_fixture_dir, file_name):
    log_file = log_fixture_dir / file_name

    raw_log = read_log_file(str(log_file))

    timestamp = extract_log_timestamp(raw_log)

    assert timestamp is not None
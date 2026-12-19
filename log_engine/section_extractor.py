
from typing import Optional
import re


def split_log_sections(raw_log: str) -> dict:
    """
    Identify the Python traceback and JVM stacktrace sections.

    Returns the complete raw log alongside the identified sections.
    """

    lines = raw_log.splitlines(keepends=True)

    jvm_start = next(
        (
            index
            for index, line in enumerate(lines)
            if "JVM stacktrace:" in line
        ),
        None
    )

    if jvm_start is not None:
        python_section = lines[:jvm_start]
        jvm_section = lines[jvm_start:]
    else:
        python_section = lines
        jvm_section = []

    return {
        "raw_log": raw_log,
        "python_section": "".join(python_section),
        "jvm_section": "".join(jvm_section) if jvm_section else None
    }



def extract_query_plan(python_section: str) -> str | None:
    """
    Extract the Spark query plan from the Python-side log.
    """

    lines = python_section.splitlines(keepends=True)

    timestamp_pattern = (
        r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+"
    )

    plan_start = next(
        (
            index
            for index, line in enumerate(lines)
            if re.sub(timestamp_pattern, "", line).lstrip().startswith("'Project")
        ),
        None
    )

    if plan_start is None:
        return None

    return "".join(lines[plan_start:]).strip()
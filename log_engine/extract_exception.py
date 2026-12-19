
import re


EXCEPTION_PATTERN = re.compile(
    r"\b([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception))\s*:"
)


def find_exception_header(python_section: str) -> dict | None:
    """
    Find the Python-facing exception header in a Python-side log section.
    """

    lines = python_section.splitlines()

    for line_number, line in enumerate(lines):
        match = EXCEPTION_PATTERN.search(line)

        if match:
            return {
                "line_number": line_number,
                "exception_type": match.group(1),
                "exception_line": line
            }

    return None


def extract_exception_message(python_section: str, header: dict) -> str:
    """
    Extract the complete exception message, including continuation lines,
    without including DataFrame or query-plan context.
    """

    lines = python_section.splitlines()
    message_lines = []

    for line in lines[header["line_number"]:]:
        
        # Remove Databricks timestamp for boundary detection only.
        content = re.sub(
            r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+",
            "",
            line
        ).strip()

        # Stop at the beginning of another identifiable section.
        if content == "JVM stacktrace:":
            break

        if content == "== DataFrame ==":
            break

        # Detect the beginning of a query plan.
        if content.startswith((
            "'Project",
            "Project ",
            "+- ",
            ":- "
        )):
            break

        message_lines.append(line)

    return "\n".join(message_lines).strip()



def structure_exception(python_section: str) -> dict:
    """
    Extract structured exception information from a Python-side log section.
    """

    header = find_exception_header(python_section)

    if header is None:
        return {
            "python_exception_type": None,
            "exception_message": None,
            "spark_error_class": None,
            "sql_state": None
        }

    complete_exception = extract_exception_message(
        python_section,
        header
    )

    exception_lines = complete_exception.splitlines()

    # Extract the text after the exception type on the first line.
    first_line = exception_lines[0]
    match = EXCEPTION_PATTERN.search(first_line)

    message_parts = [
        first_line[match.end():].strip()
    ]

    # Include continuation lines, removing their timestamps.
    for line in exception_lines[1:]:
        content = re.sub(
            r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+",
            "",
            line
        ).strip()

        if content:
            message_parts.append(content)

    message = "\n".join(message_parts).strip()

    # Extract Spark error class.
    error_class_match = re.search(
        r"\[([A-Z][A-Z0-9_]*(?:\.[A-Z0-9_]+)*)\]",
        message
    )

    spark_error_class = (
        error_class_match.group(1)
        if error_class_match
        else None
    )

    # Extract SQLSTATE.
    sql_state_match = re.search(
        r"SQLSTATE:\s*([A-Z0-9]+)",
        message
    )

    sql_state = (
        sql_state_match.group(1)
        if sql_state_match
        else None
    )

    # Remove the Spark error class from the beginning of the message.
    if error_class_match:
        message = re.sub(
            r"^\[[A-Z][A-Z0-9_]*(?:\.[A-Z0-9_]+)*\]\s*",
            "",
            message,
            count=1
        )

    # Remove SQLSTATE while retaining any additional information after it.
    if sql_state_match:
        message = re.sub(
            r"\s*SQLSTATE:\s*[A-Z0-9]+",
            "",
            message,
            count=1
        )

    return {
        "python_exception_type": header["exception_type"],
        "exception_message": message.strip(),
        "spark_error_class": spark_error_class,
        "sql_state": sql_state
    }
    
    
def extract_missing_table(exception_message: str | None) -> str | None:
    """
    Extract the missing table name from a Spark exception message.
    """

    if not exception_message:
        return None

    match = re.search(
        r"table or view\s+`([^`]+)`\s+cannot be found",
        exception_message,
        re.IGNORECASE
    )

    return match.group(1) if match else None

def extract_missing_column(exception_message: str | None) -> str | None:
    """
    Extract the unresolved column name from a Spark exception message.
    """

    if not exception_message:
        return None

    match = re.search(
        r"A column, variable, or function parameter with name [`']([^`']+)[`'] cannot be resolved",
        exception_message,
        re.IGNORECASE
    )

    return match.group(1) if match else None


def extract_suggested_columns(exception_message: str | None) -> list[str]:
    """
    Extract suggested column names from a Spark unresolved-column error.
    """

    if not exception_message:
        return []

    match = re.search(
        r"Did you mean one of the following\?\s*(.*?)(?:\?|$)",
        exception_message,
        re.IGNORECASE | re.DOTALL
    )

    if not match:
        return []

    return re.findall(r"`([^`]+)`", match.group(1))


def extract_invalid_value(exception_message: str | None) -> str | None:
    """
    Extract the invalid value from a Spark cast failure.
    """

    if not exception_message:
        return None

    match = re.search(
        r"\bThe value\s+['`](.*?)['`]\s+of the type\b",
        exception_message,
        re.IGNORECASE | re.DOTALL
    )

    return match.group(1) if match else None

def extract_source_data_type(exception_message: str | None) -> str | None:
    """
    Extract the source data type from a Spark cast failure.
    """

    if not exception_message:
        return None

    match = re.search(
        r"\bof the type\s+['\"]?([A-Za-z][A-Za-z0-9_]*)['\"]?\s+cannot be cast\b",
        exception_message,
        re.IGNORECASE
    )

    return match.group(1).upper() if match else None


def extract_target_data_type(exception_message: str | None) -> str | None:
    """
    Extract the target data type from a Spark cast failure.
    """

    if not exception_message:
        return None

    match = re.search(
        r"\bcannot be cast to\s+['\"]?([A-Za-z][A-Za-z0-9_]*)['\"]?",
        exception_message,
        re.IGNORECASE
    )

    return match.group(1).upper() if match else None


def extract_configuration_key(exception_message: str | None) -> str | None:
    """
    Extract the unavailable Spark configuration key.
    """

    if not exception_message:
        return None

    match = re.search(
        r"Configuration\s+([A-Za-z0-9_.-]+)\s+is not available",
        exception_message,
        re.IGNORECASE
    )

    return match.group(1) if match else None
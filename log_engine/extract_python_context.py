import re


def extract_python_traceback(python_section: str) -> str | None:
    """
    Extract the complete Python traceback, excluding additional
    Spark DataFrame context.
    """

    lines = python_section.splitlines(keepends=True)

    traceback_start = next(
        (
            index
            for index, line in enumerate(lines)
            if "Traceback (most recent call last):" in line
        ),
        None
    )

    if traceback_start is None:
        return None

    traceback_lines = []

    for line in lines[traceback_start:]:

        # Remove timestamp only for checking the section boundary.
        content = re.sub(
            r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+",
            "",
            line
        ).strip()

        if content == "== DataFrame ==":
            break

        traceback_lines.append(line)

    return "".join(traceback_lines).strip()



def extract_user_code_location(python_traceback: str) -> dict | None:
    """
    Extract the user notebook command location from a Python traceback.
    """

    pattern = re.compile(
        r'File "([^"]+\.ipykernel[^"]+)", '
        r'line (\d+), in (.+)'
    )

    matches = pattern.findall(python_traceback)

    if not matches:
        return None

    # The final matching notebook frame is the user-code frame.
    file_path, line_number, function = matches[-1]

    return {
        "file_path": file_path,
        "line_number": int(line_number),
        "function": function
    }
    
    
def extract_triggering_statement(
    python_traceback: str,
    user_location: dict
) -> str | None:
    """
    Extract the user-code statement associated with the notebook
    frame identified in the Python traceback.
    """

    lines = python_traceback.splitlines()

    pattern = re.compile(
        r'File "([^"]+\.ipykernel[^"]+)", '
        r'line (\d+), in (.+)'
    )

    for index, line in enumerate(lines):

        match = pattern.search(line)

        if not match:
            continue

        file_path, line_number, function = match.groups()

        if (
            file_path == user_location["file_path"]
            and int(line_number) == user_location["line_number"]
        ):
            if index + 1 >= len(lines):
                return None

            statement_line = lines[index + 1]

            # Remove the Databricks timestamp.
            statement_line = re.sub(
                r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+",
                "",
                statement_line
            )

            return statement_line.strip()

    return None

def extract_dataframe_context(python_section: str) -> str | None:
    """
    Extract the Databricks DataFrame context section
    from the Python-side log.
    """

    lines = python_section.splitlines(keepends=True)

    dataframe_start = next(
        (
            index for index, line in enumerate(lines)
            if "== DataFrame ==" in line
        ),
        None
    )

    if dataframe_start is None:
        return None

    dataframe_lines = []

    for line in lines[dataframe_start:]:
        dataframe_lines.append(line)

    return "".join(dataframe_lines).strip()
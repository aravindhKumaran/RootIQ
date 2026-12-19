import re


def extract_jvm_exception_type(jvm_section: str | None) -> str | None:
    """
    Extract the JVM exception class from the JVM stacktrace.
    """

    if not jvm_section:
        return None

    lines = jvm_section.splitlines()

    timestamp_pattern = (
        r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+"
    )

    for line in lines:

        # Remove the timestamp before checking the line.
        content = re.sub(timestamp_pattern, "", line).strip()

        # Skip the JVM stacktrace marker.
        if content == "JVM stacktrace:":
            continue

        # Match a fully qualified Java/Scala exception class.
        match = re.match(
            r"^([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)(?::|\s*$)",
            content
        )

        if match:
            return match.group(1)

    return None
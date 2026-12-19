from pathlib import Path 
import re

def read_log_file(file_path: str) -> str:
    """
    Read a complete stderr log file and return its contents.

    Args:
        file_path: Path to the raw log file.

    Returns:
        Complete log content as a string.
    """
    
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Log file not found: {path}")

    if not path.is_file():
        raise ValueError(f"Provided path is not a file: {path}")

    return path.read_text(encoding="utf-8", errors="replace")


def extract_log_timestamp(raw_log: str) -> str | None:
    """
    Extract the timestamp from the first line of the log.
    """

    first_line = raw_log.splitlines()[0] if raw_log.splitlines() else ""

    match = re.match(
        r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})",
        first_line
    )

    return match.group(1) if match else None
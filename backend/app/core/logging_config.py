import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler


def setup_logging():

    # Project root directory
    project_root = Path(__file__).resolve().parents[3]

    # Create logs directory
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)

    log_file = log_dir / "rootiq.log"

    # Log format
    log_format = (
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )

    formatter = logging.Formatter(log_format)

    # Terminal logging
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # File logging
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    # Configure root logger
    logging.basicConfig(
        level=logging.INFO,
        handlers=[
            console_handler,
            file_handler
        ],
        force=True
    )
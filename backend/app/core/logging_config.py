
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler

from backend.app.core.config import settings


def setup_logging():

    # Project root directory
    project_root = Path(__file__).resolve().parents[3]

    # Create logs directory
    log_dir = project_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "rootiq.log"

    # Resolve configured log level
    log_level_name = getattr(settings, "LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    # Log format
    log_format = (
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )

    formatter = logging.Formatter(log_format)

    # Console logging
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # File logging
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    # Configure root logger
    logging.basicConfig(
        level=log_level,
        handlers=[
            console_handler,
            file_handler,
        ],
        force=True,
    )

"""
app/utils/logger.py — Central logging setup for the whole application.

Logs go to the console and to logs/app.log (rotating file).
"""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(log_level: str, log_dir: Path, log_file: Path) -> None:
    """
    Configure root logger once when the Flask app starts.

    Args:
        log_level: e.g. "INFO", "DEBUG"
        log_dir: folder for log files (created if missing)
        log_file: path to app.log
    """
    log_dir.mkdir(parents=True, exist_ok=True)

    level = getattr(logging, log_level.upper(), logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(level)

    # Avoid duplicate handlers if create_app runs twice (tests/reload)
    if root.handlers:
        return

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    logging.getLogger("werkzeug").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a named logger (use __name__ in each module)."""
    return logging.getLogger(name)

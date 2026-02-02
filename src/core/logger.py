"""
Logging Configuration
Educational Dialogue System
"""

import sys
from pathlib import Path

from loguru import logger

from src.config import get_config


def setup_logger():
    """
    Configure Loguru logger with settings from config.

    Returns:
        Configured logger instance
    """
    # Remove default handler
    logger.remove()

    # Get config
    config = get_config()
    log_config = config.logging

    # Create log directory
    log_dir = Path(log_config.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    # Define log file paths
    app_log = log_dir / "app.log"
    error_log = log_dir / "error.log"

    # Add console handler (colorized)
    logger.add(
        sys.stderr,
        format=log_config.format,
        level=log_config.level,
        colorize=True,
    )

    # Add file handler for all logs
    logger.add(
        app_log,
        format=log_config.format,
        level=log_config.level,
        rotation=log_config.rotation,
        retention=log_config.retention,
        compression="zip",
    )

    # Add separate file handler for errors only
    logger.add(
        error_log,
        format=log_config.format,
        level="ERROR",
        rotation=log_config.rotation,
        retention=log_config.retention,
        compression="zip",
    )

    logger.info("Logger initialized")
    return logger


def get_logger(name: str | None = None):
    """
    Get a logger instance bound to a specific module.

    Args:
        name: Module name (typically __name__)

    Returns:
        Logger instance
    """
    if name:
        return logger.bind(name=name)
    return logger


# Create default logger instance
default_logger = setup_logger()

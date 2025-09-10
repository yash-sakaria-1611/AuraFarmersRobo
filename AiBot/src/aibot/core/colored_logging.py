#!/usr/bin/env python3
"""
Colored Logging Module
Provides enhanced colored logging for the AiBot application.
Supports both console (colored) and file (non-colored) logging.
"""

import logging
import sys
from typing import Dict, Optional
import colorlog
from pathlib import Path


class BaseColoredFormatter(colorlog.ColoredFormatter):
    """Base class for creating themed colored formatters."""

    def __init__(
        self,
        icon: str = "",
        log_colors: Optional[Dict[str, str]] = None,
        secondary_colors: Optional[Dict[str, Dict[str, str]]] = None,
        fmt: Optional[str] = None,
    ):
        """Initialize a flexible colored formatter."""
        if fmt is None:
            fmt = (f"%(log_color)s[%(asctime)s] [%(name)s] %(levelname)s: %(message)s")

        super().__init__(
            fmt=fmt,
            log_colors=log_colors or {},
            secondary_log_colors=secondary_colors or {},
            style="%",
        )


# --- Specialized formatters ---
class ColoredFormatter(BaseColoredFormatter):
    def __init__(self, fmt: Optional[str] = None):
        log_colors = {
            "DEBUG": "cyan",
            "INFO": "green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "bold_red",
        }
        secondary_colors = {
            "message": {
                "DEBUG": "white",
                "INFO": "white",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "bold_red",
            },
            "name": {level: "bold_blue" for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]},
        }
        super().__init__(icon="", log_colors=log_colors, secondary_colors=secondary_colors, fmt=fmt)


class RobotActivityFormatter(BaseColoredFormatter):
    def __init__(self):
        log_colors = {
            "DEBUG": "blue",
            "INFO": "bold_green",
            "WARNING": "bold_yellow",
            "ERROR": "bold_red",
            "CRITICAL": "bold_white,bg_red",
        }
        secondary_colors = {
            "message": {
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "bold_white",
            },
            "name": {level: "bold_cyan" for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]},
        }
        super().__init__(icon="🤖 ", log_colors=log_colors, secondary_colors=secondary_colors)


class SystemFormatter(BaseColoredFormatter):
    def __init__(self):
        log_colors = {
            "DEBUG": "white",
            "INFO": "bold_blue",
            "WARNING": "bold_yellow",
            "ERROR": "bold_red",
            "CRITICAL": "bold_white,bg_red",
        }
        secondary_colors = {
            "message": {
                "DEBUG": "white",
                "INFO": "blue",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "bold_white",
            }
        }
        super().__init__(icon="⚙️ ", log_colors=log_colors, secondary_colors=secondary_colors)


class CommunicationFormatter(BaseColoredFormatter):
    def __init__(self):
        log_colors = {
            "DEBUG": "cyan",
            "INFO": "bold_green",
            "WARNING": "bold_yellow",
            "ERROR": "bold_red",
            "CRITICAL": "bold_white,bg_red",
        }
        secondary_colors = {
            "message": {
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "bold_white",
            },
            "name": {level: "bold_green" for level in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]},
        }
        super().__init__(icon="🌐 ", log_colors=log_colors, secondary_colors=secondary_colors)


def setup_colored_logging(
    log_level: str = "INFO",
    use_colors: bool = True,
    log_file: Optional[str] = None,
    file_log_level: Optional[str] = None,
) -> None:
    """
    Set up colored logging for the application.

    Args:
        log_level: Console logging level.
        use_colors: Enable colored console output.
        log_file: Path to log file (if provided, logs will also go to file).
        file_log_level: Optional level for file logging (defaults to console log_level).
    """
    level = getattr(logging, log_level.upper(), logging.INFO)

    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    if use_colors and sys.stdout.isatty():
        console_handler.setFormatter(ColoredFormatter())
    else:
        console_handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(name)s] %(levelname)-8s %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ))
    root_logger.addHandler(console_handler)

    # Optional file handler
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(getattr(logging, (file_log_level or log_level).upper(), logging.INFO))
        file_handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(name)s] %(levelname)-8s %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ))
        root_logger.addHandler(file_handler)

    root_logger.setLevel(level)


def setup_module_specific_logging(log_level: str = "INFO") -> None:
    """
    Configure module-specific loggers with their own themes.
    """
    level = getattr(logging, log_level.upper(), logging.INFO)
    module_config = {
        "robot": {"formatter": RobotActivityFormatter(), "modules": ["aibot.agents", "aibot.hardware"]},
        "system": {"formatter": SystemFormatter(), "modules": ["aibot.core", "aibot.orchestrator"]},
        "communication": {"formatter": CommunicationFormatter(), "modules": ["aibot.communication"]},
    }

    for config in module_config.values():
        for module_name in config["modules"]:
            logger = logging.getLogger(module_name)
            for handler in logger.handlers[:]:
                logger.removeHandler(handler)

            handler = logging.StreamHandler(sys.stdout)
            handler.setFormatter(config["formatter"])
            handler.setLevel(level)

            logger.addHandler(handler)
            logger.setLevel(level)
            logger.propagate = False


def get_colored_logger(name: str, formatter_type: str = "default") -> logging.Logger:
    """
    Get a logger with a specific colored formatter.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    formatter_map = {
        "default": ColoredFormatter(),
        "robot": RobotActivityFormatter(),
        "system": SystemFormatter(),
        "communication": CommunicationFormatter(),
    }

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter_map.get(formatter_type, ColoredFormatter()))
    handler.setLevel(logging.INFO)

    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


def create_robot_logger(name: str) -> logging.Logger:
    return get_colored_logger(name, "robot")


def create_system_logger(name: str) -> logging.Logger:
    return get_colored_logger(name, "system")


def create_communication_logger(name: str) -> logging.Logger:
    return get_colored_logger(name, "communication")


def test_colored_logging():
    """Demonstrate colored logging with optional file logging."""
    setup_colored_logging(log_level="DEBUG", log_file="logs/test.log", use_colors=True)

    loggers = {
        "default": get_colored_logger("test.default", "default"),
        "robot": create_robot_logger("test.robot"),
        "system": create_system_logger("test.system"),
        "communication": create_communication_logger("test.communication"),
    }

    for name, logger in loggers.items():
        logger.debug(f"{name} debug message")
        logger.info(f"{name} info message")
        logger.warning(f"{name} warning message")
        logger.error(f"{name} error message")
        logger.critical(f"{name} critical message")


if __name__ == "__main__":
    test_colored_logging()

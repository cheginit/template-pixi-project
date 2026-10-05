"""Logging utilities for package_name.

Examples
--------
>>> from package_name._logging import configure_logger, logger
>>> configure_logger(verbose=True)  # doctest: +SKIP
>>> configure_logger(file="run.log")  # doctest: +SKIP
>>> logger.info("Starting pipeline")  # doctest: +SKIP
"""

from __future__ import annotations

__lazy_modules__ = ["datetime", "pathlib", "typing"]

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import IO, Literal

__all__ = [
    "configure_logger",
    "generate_log_path",
    "get_log_file_path",
    "logger",
]

logger = logging.getLogger("package_name")
logger.setLevel(logging.DEBUG)
logger.propagate = False

_file_handler: logging.FileHandler | None = None
_console_handler: logging.StreamHandler[IO[str]] | None = None

_handlers = logger.handlers
if not _handlers:
    _sh: logging.StreamHandler[IO[str]] = logging.StreamHandler(sys.stderr)
    _sh.setFormatter(logging.Formatter("%(levelname)-8s %(message)s"))
    _sh.setLevel(logging.WARNING)
    logger.addHandler(_sh)
    _console_handler = _sh


def generate_log_path(work_dir: Path, prefix: str = "package_name") -> Path:
    """Generate a timestamped log file path.

    Parameters
    ----------
    work_dir : Path
        Directory where the log file will be created.
    prefix : str, optional
        Prefix for the log file name. Defaults to ``"package_name"``.

    Returns
    -------
    Path
        Path to the log file (e.g., ``<work_dir>/package_name-20260206-140112.log``).
    """
    timestamp = datetime.now().astimezone().strftime("%Y%m%d-%H%M%S")
    return work_dir / f"{prefix}-{timestamp}.log"


def get_log_file_path() -> Path | None:
    """Get the current log file path if file logging is enabled."""
    if _file_handler is not None:
        return Path(_file_handler.baseFilename)
    return None


def _validate_level(level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | int) -> int:
    if isinstance(level, str):
        level_upper = level.upper()
        if level_upper not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            msg = f"Invalid log level: {level!r}. Must be DEBUG, INFO, WARNING, ERROR, or CRITICAL."
            raise ValueError(msg)
        return getattr(logging, level_upper)

    if level not in (
        logging.DEBUG,
        logging.INFO,
        logging.WARNING,
        logging.ERROR,
        logging.CRITICAL,
    ):
        msg = f"Invalid log level: {level!r}. Must be a valid logging level constant."
        raise ValueError(msg)
    return level


def _configure_file_handler(
    file: str | Path | None,
    file_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | int | None,
    file_mode: Literal["a", "w"],
    file_only: bool,
) -> None:
    global _file_handler  # noqa: PLW0603

    # Validate and open the new handler before touching the current setup,
    # so a rejected call leaves the existing handlers in place.
    if file_only and file is None:
        msg = "file_only=True requires file to be set."
        raise ValueError(msg)
    if file_mode not in ("a", "w"):
        msg = f"Invalid file_mode: {file_mode!r}. Must be 'a' or 'w'."
        raise ValueError(msg)
    file_level_int = _validate_level(file_level) if file_level is not None else logging.DEBUG

    new_handler = None
    if file is not None:
        filepath = Path(file)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        new_handler = logging.FileHandler(filepath, mode=file_mode)
        new_handler.setLevel(file_level_int)
        new_handler.setFormatter(
            logging.Formatter(
                fmt="[%(asctime)s] %(levelname)-8s %(message)s",
                datefmt="%Y/%m/%d %H:%M:%S",
            )
        )
        if new_handler.stream is not None:  # pyright: ignore[reportUnnecessaryComparison]
            new_handler.stream.reconfigure(line_buffering=True)

    if _file_handler is not None:
        logger.removeHandler(_file_handler)
        _file_handler.close()
    _file_handler = new_handler
    if _file_handler is not None:
        logger.addHandler(_file_handler)

    if _console_handler is not None:
        if file_only:
            logger.removeHandler(_console_handler)
        else:
            logger.addHandler(_console_handler)


def configure_logger(
    *,
    verbose: bool | None = None,
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | int | None = None,
    file: str | Path | None = None,
    file_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | int | None = None,
    file_mode: Literal["a", "w"] = "a",
    file_only: bool = False,
) -> None:
    """Configure logging settings.

    Parameters
    ----------
    verbose : bool, optional
        Shortcut: ``True`` sets console to DEBUG, ``False`` to WARNING.
        If both ``level`` and ``verbose`` are given, ``level`` wins.
    level : str or int, optional
        Console logging level (``"DEBUG"``, ``"INFO"``, ``"WARNING"``, etc.).
    file : str or Path, optional
        Enable file logging at this path. Pass ``None`` to disable file logging.
    file_level : str or int, optional
        File handler level. Defaults to ``DEBUG``.
    file_mode : {'a', 'w'}, optional
        Append or overwrite the log file. Defaults to ``'a'``.
    file_only : bool, optional
        If ``True``, disable console logging. Requires ``file`` to be set.
        Any later call without ``file_only=True`` restores console logging.

    Raises
    ------
    ValueError
        If a level or ``file_mode`` is invalid, or ``file_only`` is set without ``file``.
        The existing handlers are left unchanged.
    """
    console_level = None
    if level is not None:
        console_level = _validate_level(level)
    elif verbose is not None:
        console_level = logging.DEBUG if verbose else logging.WARNING

    _configure_file_handler(file, file_level, file_mode, file_only)

    if console_level is not None and _console_handler is not None:
        _console_handler.setLevel(console_level)

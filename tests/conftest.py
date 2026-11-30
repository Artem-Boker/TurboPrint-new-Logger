"""Common fixtures and helpers for TurboPrint-logger tests."""

from __future__ import annotations

import io
import logging
import shutil
import tempfile
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from turboprint_logger import get_logger
from turboprint_logger.core.container import Container
from turboprint_logger.core.levels import Level
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

# ---------------------------------------------------------------------------
# Temporary directories
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_path_factory() -> Iterator[Callable[[], Path]]:
    """Creates a temp dir and removes it after the test."""
    dirs: list[Path] = []

    def _make() -> Path:
        d = Path(tempfile.mkdtemp(prefix="tplog-test-"))
        dirs.append(d)
        return d

    yield _make

    for d in dirs:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------
# Default logger with a buffered stream
# ---------------------------------------------------------------------------


@pytest.fixture
def log_buf() -> tuple[Any, io.StringIO]:
    """Returns (logger, StringIO) with clean state."""
    buf = io.StringIO()
    log = get_logger(f"test-{id(buf)}")
    log.handlers.clear()
    log.filters.clear()
    log.processors.clear()
    log.tags.clear()
    log.metrics.reset()
    log.formatter.set(SimpleFormatter("${level_name}|${logger_name}|${message}"))
    log.handlers.add(StreamHandler(buf))
    log.level.set(Level.NOTSET)
    return log, buf


# ---------------------------------------------------------------------------
# Cleanup stdlib integration after each test
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _cleanup_stdlib():
    from turboprint_logger.integrations.logging import LoggingAdapter

    yield
    root = logging.getLogger()
    for h in list(root.handlers):
        if isinstance(h, LoggingAdapter):
            root.removeHandler(h)


# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------


@pytest.fixture
def isolated_container() -> Container:
    """Isolated named container."""
    name = f"test-container-{id(isolated_container)}"
    return Container.get_container(name)

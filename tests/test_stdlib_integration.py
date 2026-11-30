"""Tests for integration with the standard logging library."""

from __future__ import annotations

import logging

from turboprint_logger.core.levels import Level
from turboprint_logger.integrations.logging import (
    _STD_TO_CUSTOM_LEVEL,
    LoggingAdapter,
    install_adapter,
)


def test_adapter_explicit_mapping() -> None:
    assert _STD_TO_CUSTOM_LEVEL[logging.DEBUG] is Level.DEBUG
    assert _STD_TO_CUSTOM_LEVEL[logging.INFO] is Level.INFO
    assert _STD_TO_CUSTOM_LEVEL[logging.WARNING] is Level.WARNING
    assert _STD_TO_CUSTOM_LEVEL[logging.ERROR] is Level.ERROR
    assert _STD_TO_CUSTOM_LEVEL[logging.CRITICAL] is Level.CRITICAL


def test_adapter_convert_level_direct() -> None:
    adapter = LoggingAdapter()
    assert adapter._convert_level(10) is Level.DEBUG
    assert adapter._convert_level(20) is Level.INFO
    assert adapter._convert_level(30) is Level.WARNING
    assert adapter._convert_level(40) is Level.ERROR
    assert adapter._convert_level(50) is Level.CRITICAL


def test_stdlib_forwarding(log_buf) -> None:
    log, buf = log_buf
    install_adapter()
    try:
        std = logging.getLogger(log.name)
        std.setLevel(logging.DEBUG)
        std.warning("from-stdlib")
    finally:
        root = logging.getLogger()
        for h in list(root.handlers):
            if isinstance(h, LoggingAdapter):
                root.removeHandler(h)
    out = buf.getvalue()
    assert "from-stdlib" in out
    assert "WARNING" in out


def test_stdlib_all_levels_forwarding(log_buf) -> None:
    log, buf = log_buf
    install_adapter()
    try:
        std = logging.getLogger(log.name)
        std.setLevel(logging.DEBUG)
        std.debug("dbg")
        std.info("inf")
        std.warning("wrn")
        std.error("err")
        std.critical("crt")
    finally:
        root = logging.getLogger()
        for h in list(root.handlers):
            if isinstance(h, LoggingAdapter):
                root.removeHandler(h)
    out = buf.getvalue()
    for level_name, marker in (
        ("DEBUG", "dbg"),
        ("INFO", "inf"),
        ("WARNING", "wrn"),
        ("ERROR", "err"),
        ("CRITICAL", "crt"),
    ):
        line = next((ln for ln in out.splitlines() if marker in ln), None)
        assert line is not None, f"{marker} missing: {out!r}"
        assert level_name in line, f"{marker}: {line!r}"


def test_stdlib_custom_extra(log_buf) -> None:
    log, buf = log_buf
    install_adapter()
    try:
        std = logging.getLogger(log.name)
        std.setLevel(logging.DEBUG)
        std.info("extra-test", extra={"user_id": 42, "action": "login"})
    finally:
        root = logging.getLogger()
        for h in list(root.handlers):
            if isinstance(h, LoggingAdapter):
                root.removeHandler(h)
    assert "extra-test" in buf.getvalue()


def test_stdlib_exception_forwarding(log_buf) -> None:
    log, buf = log_buf
    install_adapter()
    try:
        std = logging.getLogger(log.name)
        std.setLevel(logging.DEBUG)
        try:
            1 / 0  # noqa: B018
        except ZeroDivisionError:
            std.exception("boom")
    finally:
        root = logging.getLogger()
        for h in list(root.handlers):
            if isinstance(h, LoggingAdapter):
                root.removeHandler(h)
    out = buf.getvalue()
    assert "boom" in out
    assert "ERROR" in out


def test_install_adapter_idempotent() -> None:

    root = logging.getLogger()
    before = sum(1 for h in root.handlers if type(h).__name__ == "LoggingAdapter")
    install_adapter()
    install_adapter()
    after = sum(1 for h in root.handlers if type(h).__name__ == "LoggingAdapter")
    assert after - before <= 1
    for h in list(root.handlers):
        if isinstance(h, LoggingAdapter):
            root.removeHandler(h)

            root.removeHandler(h)

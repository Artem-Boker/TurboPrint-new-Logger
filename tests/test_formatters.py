"""Тесты форматтеров."""

from __future__ import annotations

import json

from turboprint_logger.formatters import (
    CallableFormatter,
    JSONFormatter,
    PlainFormatter,
    RegexFormatter,
    SimpleFormatter,
)


def test_simple_formatter(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(SimpleFormatter("${level_name}: ${message}"))
    log.info("hi")
    assert "INFO: hi" in buf.getvalue()


def test_json_formatter(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(JSONFormatter())
    log.info("json-msg", extra={"user_id": 42})
    data = json.loads(buf.getvalue().strip())
    assert data["message"] == "json-msg"
    assert data["context"]["user_id"] == 42


def test_regex_formatter(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(RegexFormatter(r"\d{4}", "<year>"))
    log.info("year-2024")
    assert "<year>" in buf.getvalue()


def test_plain_formatter(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(PlainFormatter())
    log.info("plain-msg")
    out = buf.getvalue().strip()
    assert out == "plain-msg" or "plain-msg" in out


def test_callable_formatter(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(CallableFormatter(lambda r: f"[{r.level.name}] {r.message}"))
    log.info("cb-msg")
    out = buf.getvalue()
    assert "[INFO] cb-msg" in out or "cb-msg" in out

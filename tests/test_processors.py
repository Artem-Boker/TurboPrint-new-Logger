"""Тесты процессоров (включая уже реализованные FieldsProcessor и CallbackProcessor)."""

from __future__ import annotations

from turboprint_logger.processors import (
    CallbackProcessor,
    FieldsProcessor,
    MessageContextProcessor,
    SecurityProcessor,
)


def test_security_processor(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(
        __import__(
            "turboprint_logger.formatters", fromlist=["SimpleFormatter"]
        ).SimpleFormatter("${context}")
    )
    log.processors.add(SecurityProcessor())
    log.info("login", extra={"password": "secret-xyz", "user": "alice"})
    out = buf.getvalue()
    assert "secret-xyz" not in out, f"password leaked: {out!r}"
    assert "alice" in out, f"user stripped: {out!r}"


def test_message_context_processor(log_buf) -> None:
    log, buf = log_buf
    log.processors.add(MessageContextProcessor(user="alice"))
    log.info("a=${user}")
    out = buf.getvalue()
    assert "a=alice" in out, f"placeholder not substituted: {out!r}"


def test_fields_processor_rename_remove_add(log_buf) -> None:
    from turboprint_logger.formatters import SimpleFormatter

    log, buf = log_buf
    log.formatter.set(SimpleFormatter("${context}"))
    log.processors.add(
        FieldsProcessor(
            rename={"trace_id": "trace"},
            remove=["internal"],
            add={"env": "prod"},
        )
    )
    log.info("fields", extra={"trace_id": "abc", "internal": "x", "keep": "y"})
    out = buf.getvalue()
    assert "trace" in out
    assert "abc" in out
    assert "internal" not in out
    assert "keep" in out
    assert "env" in out
    assert "prod" in out


def test_fields_processor_order_is_deterministic(log_buf) -> None:
    """rename -> remove -> add: add can resurrect a removed key."""
    from turboprint_logger.formatters import SimpleFormatter

    log, buf = log_buf
    log.formatter.set(SimpleFormatter("${context}"))
    log.processors.add(
        FieldsProcessor(
            rename={"a": "b"},
            remove=["b"],
            add={"b": "resurrected"},
        )
    )
    log.info("order", extra={"a": "1"})
    out = buf.getvalue()
    assert "resurrected" in out


def test_callback_processor_on_start_on_end(log_buf) -> None:
    from turboprint_logger.formatters import SimpleFormatter

    log, _buf = log_buf
    log.formatter.set(SimpleFormatter("${message}"))
    calls: list[str] = []

    log.processors.add(
        CallbackProcessor(
            on_start=lambda r: calls.append("start") or r,
            on_end=lambda r: calls.append("end") or r,
        )
    )
    log.info("cb-test")
    assert "start" in calls
    assert "end" in calls

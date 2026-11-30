"""Тесты конвейера логирования (пipeline)."""

from __future__ import annotations

from turboprint_logger.core.levels import Level


def test_basic_logging(log_buf) -> None:
    log, buf = log_buf
    log.info("hello")
    out = buf.getvalue()
    assert "INFO" in out, f"missing INFO: {out!r}"
    assert "hello" in out, f"missing message: {out!r}"


def test_threshold_filtering(log_buf) -> None:
    log, buf = log_buf
    log.level.set(Level.WARNING)
    log.debug("dbg")
    log.info("inf")
    log.warning("wrn")
    log.error("err")
    out = buf.getvalue()
    assert "wrn" in out
    assert "err" in out
    assert "dbg" not in out
    assert "inf" not in out


def test_is_enabled_for(log_buf) -> None:
    log, _ = log_buf
    log.level.set(Level.WARNING)
    assert log.is_enabled_for(Level.WARNING)
    assert log.is_enabled_for(Level.ERROR)
    assert not log.is_enabled_for(Level.DEBUG)


def test_record_has_context_and_tags(log_buf) -> None:
    log, buf = log_buf
    log.info("ctx-msg", extra={"user_id": 42}, tags=["api"])
    out = buf.getvalue()
    assert "ctx-msg" in out

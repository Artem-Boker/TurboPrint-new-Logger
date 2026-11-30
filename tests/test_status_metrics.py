"""Тесты статусов и метрик."""

from __future__ import annotations

from turboprint_logger.core.levels import Level


def test_status_components_present(log_buf) -> None:
    log, _ = log_buf
    for name in (
        "logger",
        "handlers",
        "filters",
        "global_handlers",
        "global_filters",
    ):
        assert getattr(log.status, name).get() is True


def test_status_master_switch(log_buf) -> None:
    log, buf = log_buf
    log.status.logger.disable()
    try:
        log.info("suppressed")
    finally:
        log.status.logger.enable()
    log.info("back")
    out = buf.getvalue()
    assert "suppressed" not in out
    assert "back" in out


def test_temporary_status(log_buf) -> None:
    log, buf = log_buf
    with log.status.handlers.temporary(status=False):
        log.info("hidden")
    log.info("visible")
    out = buf.getvalue()
    assert "visible" in out
    assert "hidden" not in out


def test_metrics(log_buf) -> None:
    log, _ = log_buf
    log.metrics.reset()
    log.info("m1")
    log.warning("m2")
    log.error("m3")
    items = log.metrics.items()
    assert items.get(Level.INFO, 0) >= 1
    assert items.get(Level.WARNING, 0) >= 1
    assert items.get(Level.ERROR, 0) >= 1

"""Тесты декораторов."""

from __future__ import annotations

from turboprint_logger.decorators import deprecated, event, retry, timed


def test_decorator_timed(log_buf) -> None:
    log, _ = log_buf

    @timed(log)
    def f() -> int:
        return 42

    assert f() == 42


def test_decorator_retry(log_buf) -> None:
    """RetryDecorator: first positional is max_attempts, not logger."""
    log, _ = log_buf
    calls = [0]

    @retry(logger=log, max_attempts=3, delay=0.01)
    def eventually() -> str:
        calls[0] += 1
        if calls[0] < 2:
            msg = "transient"
            raise ValueError(msg)
        return "ok"

    assert eventually() == "ok"
    assert calls[0] == 2


def test_decorator_event(log_buf) -> None:
    log, buf = log_buf

    @event(log)
    def handler(x: int) -> int:
        return x * 2

    result = handler(21)
    assert result == 42
    out = buf.getvalue()
    assert "entry" in out.lower() or "calling" in out.lower(), (
        f"no entry event in {out!r}"
    )


def test_decorator_deprecated(log_buf) -> None:
    _log, _ = log_buf

    @deprecated(message="use old_v2")
    def old() -> str:
        return "ok"

    assert old() == "ok"

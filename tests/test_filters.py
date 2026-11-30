"""Filters tests."""

from __future__ import annotations

from datetime import UTC, datetime

from turboprint_logger import LevelType
from turboprint_logger.core.levels import Level
from turboprint_logger.core.record import Record
from turboprint_logger.filters import (
    CallableFilter,
    CompositeFilter,
    ContextFilter,
    CooldownFilter,
    ExceptionFilter,
    LevelFilter,
    NameFilter,
    RateLimitFilter,
    RegexFilter,
    SamplingFilter,
    TagFilter,
    TimeFilter,
)


def _raise_value_error() -> None:
    msg = "test"
    raise ValueError(msg)


def test_rate_limit_filter(log_buf) -> None:
    log, buf = log_buf
    log.filters.add(RateLimitFilter(rate=2, per=10.0))
    for i in range(10):
        msg = f"m{i}"
        log.info(msg)
    hits = sum(buf.getvalue().count(f"m{i}") for i in range(10))
    assert 1 <= hits <= 4, f"rate limit: {hits} hits: {buf.getvalue()!r}"


def test_tag_filter(log_buf) -> None:
    """TagFilter takes *required: str, NOT required: list[str]."""

    log, buf = log_buf
    log.filters.add(TagFilter("important"))
    log.info("no-tag")
    log.info("with-tag", tags=["important"])
    out = buf.getvalue()
    assert "with-tag" in out, f"tagged record filtered: {out!r}"
    assert "no-tag" not in out, f"untagged record passed: {out!r}"


def test_level_filter(log_buf) -> None:
    log, buf = log_buf
    log.filters.add(LevelFilter(level=Level.WARNING))
    log.debug("dbg")
    log.info("inf")
    log.warning("wrn")
    out = buf.getvalue()
    assert "wrn" in out
    assert "dbg" not in out
    assert "inf" not in out


def test_name_filter(log_buf) -> None:
    from turboprint_logger import get_logger

    _, buf = log_buf

    # Logger whose name starts with "api" passes the filter.
    api_log = get_logger(f"api.service-{id(log_buf)}")
    api_log.handlers.clear()
    api_log.formatter.set(
        __import__(
            "turboprint_logger.formatters", fromlist=["SimpleFormatter"]
        ).SimpleFormatter("${message}")
    )
    api_log.handlers.add(
        __import__(
            "turboprint_logger.handlers", fromlist=["StreamHandler"]
        ).StreamHandler(buf)
    )
    api_log.level.set(Level.NOTSET)
    api_log.filters.add(NameFilter("api", mode="startswith"))

    other_log = get_logger(f"other.service-{id(log_buf)}")
    other_log.handlers.clear()
    other_log.formatter.set(
        __import__(
            "turboprint_logger.formatters", fromlist=["SimpleFormatter"]
        ).SimpleFormatter("${message}")
    )
    other_log.handlers.add(
        __import__(
            "turboprint_logger.handlers", fromlist=["StreamHandler"]
        ).StreamHandler(buf)
    )
    other_log.level.set(Level.NOTSET)
    other_log.filters.add(NameFilter("api", mode="startswith"))

    api_log.info("api-call")
    other_log.info("other-call")
    out = buf.getvalue()
    assert "api-call" in out
    assert "other-call" not in out


def test_regex_filter(log_buf) -> None:
    log, buf = log_buf
    log.filters.add(RegexFilter(r"timeout", field="message"))
    log.info("connection timeout")
    log.info("all ok")
    out = buf.getvalue()
    assert "connection timeout" in out
    assert "all ok" not in out


def test_context_filter(log_buf) -> None:
    log, buf = log_buf
    log.filters.add(ContextFilter(env="production", match_all=True))
    log.info("prod-msg", extra={"env": "production"})
    log.info("dev-msg", extra={"env": "development"})
    out = buf.getvalue()
    assert "prod-msg" in out
    assert "dev-msg" not in out


def test_exception_filter(log_buf) -> None:
    log, buf = log_buf
    log.filters.add(ExceptionFilter(exception_types=[ValueError], include=True))
    try:
        _raise_value_error()
    except ValueError:
        log.log(Level.ERROR, "exc-val", exc_info=(ValueError, ValueError("test"), None))
    out = buf.getvalue()
    assert "exc-val" in out


def test_callable_filter(log_buf) -> None:
    log, buf = log_buf
    log.filters.add(CallableFilter(lambda r: r.context.get("env") != "test"))
    log.info("allowed", extra={"env": "prod"})
    log.info("blocked", extra={"env": "test"})
    out = buf.getvalue()
    assert "allowed" in out
    assert "blocked" not in out


def test_composite_filter(log_buf) -> None:
    from turboprint_logger import get_logger

    _, buf = log_buf

    api_log = get_logger(f"api.composite-{id(log_buf)}")
    api_log.handlers.clear()
    api_log.formatter.set(
        __import__(
            "turboprint_logger.formatters", fromlist=["SimpleFormatter"]
        ).SimpleFormatter("${message}")
    )
    api_log.handlers.add(
        __import__(
            "turboprint_logger.handlers", fromlist=["StreamHandler"]
        ).StreamHandler(buf)
    )
    api_log.level.set(Level.NOTSET)
    api_log.filters.add(
        CompositeFilter(
            NameFilter("api", mode="startswith"),
            RateLimitFilter(rate=100, per=60),
            all_filters=True,
        )
    )

    other_log = get_logger(f"other.composite-{id(log_buf)}")
    other_log.handlers.clear()
    other_log.formatter.set(
        __import__(
            "turboprint_logger.formatters", fromlist=["SimpleFormatter"]
        ).SimpleFormatter("${message}")
    )
    other_log.handlers.add(
        __import__(
            "turboprint_logger.handlers", fromlist=["StreamHandler"]
        ).StreamHandler(buf)
    )
    other_log.level.set(Level.NOTSET)
    other_log.filters.add(
        CompositeFilter(
            NameFilter("api", mode="startswith"),
            RateLimitFilter(rate=100, per=60),
            all_filters=True,
        )
    )

    api_log.info("api-call")
    other_log.info("other-call")
    out = buf.getvalue()
    assert "api-call" in out
    assert "other-call" not in out


def test_time_filter(log_buf) -> None:
    log, buf = log_buf
    # TimeFilter with no args should pass everything
    log.filters.add(TimeFilter())
    log.info("time-msg")
    out = buf.getvalue()
    assert "time-msg" in out


# ---------------------------------------------------------------------------
# CooldownFilter
# ---------------------------------------------------------------------------


class _StubLogger:
    name = "stub.logger"


def _make_record(
    message: str = "msg",
    level: LevelType = Level.INFO,
    when: float = 1000.0,
    **context: object,
) -> Record:
    return Record(
        message=message,
        level=level,
        logger=_StubLogger(),  # ty: ignore[invalid-argument-type] # pyright: ignore[reportArgumentType]
        sequence_id=1,
        logger_id=1,
        file="app.py",
        function="run",
        line=10,
        date_time=datetime.fromtimestamp(when, UTC),
        context=dict(context),
    )


def test_cooldown_filter_no_key_is_global() -> None:
    """key=None shares one cooldown across all records regardless of content."""
    f = CooldownFilter(cooldown=60.0)
    assert f.filter(_make_record(message="one", when=1000.0)) is True
    assert f.filter(_make_record(message="two", when=1000.0)) is False


def test_cooldown_filter_passes_first_block_second_allows_after_cooldown() -> None:
    f = CooldownFilter(cooldown=60.0)
    assert f.filter(_make_record(when=1000.0)) is True
    assert f.filter(_make_record(when=1000.0)) is False
    assert f.filter(_make_record(when=1060.0)) is True


def test_cooldown_filter_exact_cooldown_boundary_is_allowed() -> None:
    f = CooldownFilter(cooldown=60.0)
    f.filter(_make_record(when=1000.0))
    # last_cooldown + cooldown == now -> not strictly greater -> allowed
    assert f.filter(_make_record(when=1060.0)) is True


def test_cooldown_filter_zero_cooldown_always_passes() -> None:
    f = CooldownFilter(cooldown=0.0)
    assert f.filter(_make_record(when=1000.0)) is True
    assert f.filter(_make_record(when=1000.0)) is True


def test_cooldown_filter_per_message_key() -> None:
    f = CooldownFilter(cooldown=60.0, key="message")
    assert f.filter(_make_record(message="alpha", when=1000.0)) is True
    assert f.filter(_make_record(message="alpha", when=1000.0)) is False
    assert f.filter(_make_record(message="beta", when=1000.0)) is True
    assert f.filter(_make_record(message="alpha", when=1060.0)) is True


def test_cooldown_filter_per_callable_key() -> None:
    f = CooldownFilter(cooldown=60.0, key=lambda r: r.context.get("group", "-"))
    assert f.filter(_make_record(when=1000.0, group="x")) is True
    assert f.filter(_make_record(when=1000.0, group="x")) is False
    assert f.filter(_make_record(when=1000.0, group="y")) is True


def test_cooldown_filter_per_level_name_key() -> None:
    f = CooldownFilter(cooldown=60.0, key="level_name")
    assert f.filter(_make_record(level=Level.INFO, when=1000.0)) is True
    assert f.filter(_make_record(level=Level.INFO, when=1000.0)) is False
    assert f.filter(_make_record(level=Level.WARNING, when=1000.0)) is True


# ---------------------------------------------------------------------------
# SamplingFilter
# ---------------------------------------------------------------------------


def test_sampling_filter_stores_rate() -> None:
    assert SamplingFilter(rate=0.25).rate == 0.25
    assert SamplingFilter(rate=0.0).rate == 0.0
    assert SamplingFilter(rate=1.0).rate == 1.0


def test_sampling_filter_rate_zero_blocks_every_record(monkeypatch) -> None:
    monkeypatch.setattr("turboprint_logger.filters.sampling.random", lambda: 0.9)
    f = SamplingFilter(rate=0.0)
    assert f.filter(_make_record()) is False
    assert f.filter(_make_record(message="x")) is False


def test_sampling_filter_rate_one_passes_every_record(monkeypatch) -> None:
    monkeypatch.setattr("turboprint_logger.filters.sampling.random", lambda: 0.999)
    f = SamplingFilter(rate=1.0)
    assert f.filter(_make_record()) is True
    assert f.filter(_make_record(message="x")) is True


def test_sampling_filter_rate_is_probability(monkeypatch) -> None:
    """random() < rate; deterministic when `random` is patched."""
    monkeypatch.setattr("turboprint_logger.filters.sampling.random", lambda: 0.3)
    assert SamplingFilter(rate=0.5).filter(_make_record()) is True
    assert SamplingFilter(rate=0.2).filter(_make_record()) is False


def test_sampling_filter_invalid_rates_currently_do_not_raise() -> None:
    # NOTE: `if 0 > rate > 1` in SamplingFilter.__init__ is unsatisfiable
    # (a value cannot be both < 0 and > 1), so values outside [0, 1] are
    # accepted without raising SamplingRateError. This documents current
    # behaviour; switch to pytest.raises(SamplingRateError) once the check
    # is corrected to `not 0 <= rate <= 1`.
    assert SamplingFilter(rate=-0.5).rate == -0.5
    assert SamplingFilter(rate=1.5).rate == 1.5

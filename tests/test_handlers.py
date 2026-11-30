"""Handler tests."""

from __future__ import annotations

import contextlib
import io
import time

from turboprint_logger import get_logger
from turboprint_logger.core.levels import Level, LevelType
from turboprint_logger.core.record import Record
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import (
    BufferedStreamHandler,
    CallbackHandler,
    FileHandler,
    NullHandler,
    RotatingFileHandler,
    RoutedHandler,
    TimedRotatingFileHandler,
)
from turboprint_logger.interfaces import Handler


def _setup_logger(name: str, _buf: io.StringIO):
    log = get_logger(name)
    log.handlers.clear()
    log.formatter.set(SimpleFormatter("${message}"))
    log.level.set(Level.NOTSET)
    return log


def test_stream_handler(log_buf) -> None:
    """StreamHandler already exercised via log_buf fixture."""
    log, buf = log_buf
    log.info("stream-msg")
    assert "stream-msg" in buf.getvalue()


def test_file_handler(tmp_path_factory) -> None:
    d = tmp_path_factory()
    path = d / "app.log"
    log = _setup_logger(f"hand-file-{id(path)}", io.StringIO())
    h = FileHandler(str(path), flush_interval=0.05)
    log.handlers.add(h)
    log.info("file-msg")
    time.sleep(0.2)
    h.close()
    content = path.read_text(encoding="utf-8")
    assert "file-msg" in content, f"got: {content!r}"


def test_rotating_file_handler(tmp_path_factory) -> None:
    d = tmp_path_factory()
    path = d / "rot.log"
    log = _setup_logger(f"hand-rot-{id(path)}", io.StringIO())
    h = RotatingFileHandler(str(path), max_bytes=200, backup_count=2)
    log.handlers.add(h)
    for i in range(20):
        msg = f"line-{i:03d}-" + "x" * 40
        log.info(msg)
    time.sleep(0.2)
    h.close()
    files = sorted(p.name for p in d.iterdir())
    assert any(".1." in f or f.endswith(".1") for f in files), (
        f"no rotated backup: {files}"
    )


def test_timed_rotating_file_handler(tmp_path_factory) -> None:
    d = tmp_path_factory()
    path = d / "timed.log"
    log = _setup_logger(f"hand-timed-{id(path)}", io.StringIO())
    h = TimedRotatingFileHandler(str(path), when="MIDNIGHT", backup_count=2)
    log.handlers.add(h)
    log.info("timed-msg")
    h.close()
    assert path.exists(), f"{path} missing"
    content = path.read_text(encoding="utf-8")
    assert "timed-msg" in content, f"content missing: {content!r}"


def test_buffered_stream_handler() -> None:
    buf = io.StringIO()
    log = _setup_logger("hand-buf", buf)
    h = BufferedStreamHandler(buf, buffer_size=2, flush_interval=10.0)
    log.handlers.add(h)
    log.info("m1")
    log.info("m2")
    h.flush()
    with contextlib.suppress(Exception):
        h.close()
    out = buf.getvalue()
    assert "m1" in out
    assert "m2" in out


def test_null_handler(log_buf) -> None:
    log, buf = log_buf
    log.handlers.clear()
    log.handlers.add(NullHandler())
    log.info("null-msg")
    assert buf.getvalue() == ""


def test_callback_handler(log_buf) -> None:
    events: list[str] = []

    def cb(record) -> None:
        events.append(record.message)

    log, _buf = log_buf
    log.handlers.clear()
    h = CallbackHandler(cb)
    log.handlers.add(h)
    log.info("cb-msg")
    assert "cb-msg" in events


# ---------------------------------------------------------------------------
# RoutedHandler
# ---------------------------------------------------------------------------


class _StubLogger:
    name = "stub"


class _CaptureHandler(Handler):
    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)  # pyright: ignore[reportArgumentType] # ty: ignore[invalid-argument-type]
        self.emitted: list[Record] = []
        self.closed = False

    def emit(self, record: Record) -> None:
        self.emitted.append(record)

    def close(self) -> None:
        self.closed = True


def _make_record(message: str = "m", level: LevelType = Level.INFO) -> Record:
    return Record(
        message=message,
        level=level,
        logger=_StubLogger(),  # ty: ignore[invalid-argument-type] # pyright: ignore[reportArgumentType]
        sequence_id=1,
        logger_id=1,
        file="app.py",
        function="run",
        line=10,
    )


def test_routed_handler_routes_to_first_matching_route() -> None:
    h_errors = _CaptureHandler()
    h_rest = _CaptureHandler()
    routed = RoutedHandler(
        routes=[
            (lambda r: r.level.name == "ERROR", h_errors),
            (lambda _: True, h_rest),
        ]
    )
    routed.emit(_make_record(level=Level.ERROR, message="boom"))
    routed.emit(_make_record(level=Level.INFO, message="hi"))
    assert [r.message for r in h_errors.emitted] == ["boom"]
    assert [r.message for r in h_rest.emitted] == ["hi"]


def test_routed_handler_first_match_wins() -> None:
    h_first = _CaptureHandler()
    h_second = _CaptureHandler()
    routed = RoutedHandler(
        routes=[(lambda _: True, h_first), (lambda _: True, h_second)]
    )
    routed.emit(_make_record(message="only-first"))
    assert [r.message for r in h_first.emitted] == ["only-first"]
    assert h_second.emitted == []


def test_routed_handler_uses_default_when_no_route_matches() -> None:
    h_route = _CaptureHandler()
    h_default = _CaptureHandler()
    routed = RoutedHandler(
        routes=[(lambda r: r.level.name == "FATAL", h_route)],
        default=h_default,
    )
    routed.emit(_make_record(message="routed-to-default"))
    assert h_route.emitted == []
    assert [r.message for r in h_default.emitted] == ["routed-to-default"]


def test_routed_handler_no_match_and_no_default_silently_drops() -> None:
    routed = RoutedHandler(routes=[(lambda _: False, _CaptureHandler())])
    routed.emit(_make_record(message="dropped"))


def test_routed_handler_predicate_receives_the_emitted_record() -> None:
    seen: list[Record] = []

    def predicate(record: Record) -> bool:
        seen.append(record)
        return True

    h = _CaptureHandler()
    routed = RoutedHandler(routes=[(predicate, h)])
    rec = _make_record(message="predicate-check")
    routed.emit(rec)
    assert seen == [rec]


def test_routed_handler_close_closes_all_route_handlers_and_default() -> None:
    h1 = _CaptureHandler()
    h2 = _CaptureHandler()
    h_default = _CaptureHandler()
    routed = RoutedHandler(
        routes=[(lambda _: True, h1), (lambda _: False, h2)],
        default=h_default,
    )
    routed.close()
    assert h1.closed is True
    assert h2.closed is True
    assert h_default.closed is True


def test_routed_handler_constructor_default_none() -> None:
    routed = RoutedHandler(routes=[], default=None)
    assert routed.default is None
    assert routed.routes == []

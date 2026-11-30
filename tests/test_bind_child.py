"""Тесты bind() и get_child()."""

from __future__ import annotations

from turboprint_logger.formatters import SimpleFormatter


def test_bind(log_buf) -> None:
    log, buf = log_buf
    log.formatter.set(SimpleFormatter("${message}|${tags}"))
    bound = log.bind("mytag", user_id=42)
    bound.info("bound-msg")
    out = buf.getvalue()
    assert "bound-msg" in out
    assert "mytag" in out


def test_get_child(log_buf) -> None:
    from turboprint_logger.handlers import StreamHandler

    parent, _pbuf = log_buf
    child = parent.get_child("sub")
    child.handlers.clear()
    cbuf = __import__("io").StringIO()
    child.handlers.add(StreamHandler(cbuf))
    child.info("child-msg")
    assert "child-msg" in cbuf.getvalue()


def test_bind_inherits_context(log_buf) -> None:
    log, buf = log_buf
    log.context.update(request_id="abc-123")
    bound = log.bind(user="alice")
    bound.info("bound-with-context")
    out = buf.getvalue()
    assert "bound-with-context" in out

"""Тесты модели записи Record."""

from __future__ import annotations

import io

from turboprint_logger.core.levels import Level
from turboprint_logger.core.record import Record
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler
from turboprint_logger.interfaces import Processor


class _Recorder(Processor):
    def __init__(self) -> None:
        self.records: list[Record] = []

    def start(self, record: Record) -> Record:
        self.records.append(record.copy())
        return record


def _make_test_logger(name: str, buf: io.StringIO):
    from turboprint_logger import get_logger

    log = get_logger(name)
    log.handlers.clear()
    log.filters.clear()
    log.processors.clear()
    log.tags.clear()
    log.metrics.reset()
    log.formatter.set(SimpleFormatter("${level_name}|${logger_name}|${message}"))
    log.handlers.add(StreamHandler(buf))
    log.level.set(Level.NOTSET)
    return log


def test_record_fields() -> None:
    fields = {f.name for f in Record.__dataclass_fields__.values()}
    assert "sequence_id" in fields
    assert "trace_id" not in fields


def test_record_sequence_id_increments() -> None:
    buf = io.StringIO()
    recorder = _Recorder()
    log = _make_test_logger(f"seq-{id(recorder)}", buf)
    log.processors.add(recorder)
    log.info("m1")
    log.info("m2")
    assert len(recorder.records) >= 2
    seqs = [r.sequence_id for r in recorder.records[-2:]]
    assert seqs[0] < seqs[1]


def test_record_copy_is_independent() -> None:
    buf = io.StringIO()
    rec = _Recorder()
    log = _make_test_logger(f"copy-{id(rec)}", buf)
    log.processors.add(rec)
    log.info("orig", extra={"key": "val"})
    assert len(rec.records) == 1
    rec.records[0].context["mutated"] = True
    # Original context should not be affected
    assert "mutated" not in log.context.get()

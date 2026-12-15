from __future__ import annotations

from turboprint_logger.core.record import Record
from turboprint_logger.formatters.structured import StructuredFormatter
from turboprint_logger.utils.imports import try_import

__all__ = ("JSONFormatter",)

_orjson = try_import("orjson")
_Encoder = try_import("msgspec.json", "Encoder")
_ujson_dumps = try_import("ujson", "dumps")


class JSONFormatter(StructuredFormatter):
    def format(self, record: Record) -> str:
        data = self._build_dict(record)
        if _orjson:
            return _orjson.dumps(
                data, default=self._default_serializer, option=0
            ).decode("utf-8")
        if _Encoder:
            return (
                _Encoder(enc_hook=self._default_serializer, order="deterministic")
                .encode(data)
                .decode("utf-8")
            )
        if not (dumps := _ujson_dumps):
            from json import dumps  # ruff: ignore[import-outside-top-level]
        return dumps(
            data, ensure_ascii=False, default=self._default_serializer, sort_keys=False
        )

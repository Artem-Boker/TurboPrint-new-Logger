from __future__ import annotations

from collections.abc import Iterable
from typing import Literal

from markupsafe import escape

from turboprint_logger.core.record import Record
from turboprint_logger.formatters.json import JSONFormatter
from turboprint_logger.formatters.structured import StructuredFormatter

__all__ = ("HTMLFormatter",)


class HTMLFormatter(StructuredFormatter):
    __slots__ = ("exclude", "include", "rename", "sort_keys", "template")

    def __init__(
        self,
        template: Literal["pre", "table"] = "table",
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] | None = None,
        rename: dict[str, str] | None = None,
        sort_keys: bool = False,
    ) -> None:
        super().__init__(
            include=include, exclude=exclude, rename=rename, sort_keys=sort_keys
        )
        self.template = template

    def format(self, record: Record) -> str:
        data = self._build_dict(record)
        if self.template == "table":
            rows = "".join(
                f"<tr><th>{key}</th><td>{escape(str(value))!s}</td></tr>"
                for key, value in data.items()
            )
            return f"<table>{rows}</table>"

        if self.template == "pre":
            data = JSONFormatter().format(record)
            return f"<pre>{escape(str(data))!s}</pre>"

        msg = f"Unknown template: {self.template}"
        raise ValueError(msg)

from __future__ import annotations

from collections.abc import Iterable, Mapping

from turboprint_logger.core.record import Record
from turboprint_logger.interfaces import Processor

__all__ = ("FieldsProcessor",)


class FieldsProcessor(Processor):
    __slots__ = ("_key_ignore_case", "add", "remove", "rename")

    def __init__(
        self,
        *,
        rename: Mapping[str, str] | None = None,
        remove: Iterable[str] | None = None,
        add: Mapping[str, object] | None = None,
        key_ignore_case: bool = False,
    ) -> None:
        self._key_ignore_case = key_ignore_case

        if rename:
            if key_ignore_case:
                self.rename = {
                    key.lower(): value.lower() for key, value in rename.items()
                }
            else:
                self.rename = dict(rename)
        else:
            self.rename = None

        if remove:
            if key_ignore_case:
                self.remove = [element.lower() for element in remove]
            else:
                self.remove = list(remove)
        else:
            self.remove = None

        if add:
            if key_ignore_case:
                self.add = {key.lower(): value for key, value in add.items()}
            else:
                self.add = dict(add)
        else:
            self.add = None

    def start(self, record: Record) -> Record | None:
        context = (
            {key.lower(): value for key, value in record.context.items()}
            if self._key_ignore_case
            else record.context.copy()
        )

        if self.rename:
            for key, value in self.rename.items():
                if key in context:
                    context[value] = context.pop(key)

        if self.remove:
            for key in self.remove:
                if key in context:
                    context.pop(key)

        if self.add:
            context.update(self.add)

        record.context = context
        return record

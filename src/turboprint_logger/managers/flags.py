from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import RLock
from typing import Any

from turboprint_logger.managers._mixins import TemporaryMixin


class FlagsManager(TemporaryMixin[dict]):
    """ContextVar-backed named boolean flags with lazy registration.

    ``get(name)`` при отсутствии флага регистрирует его c ``default``
    (по умолчанию ``False``) и возвращает ``default``. Хранение —
    copy-on-write ``dict`` в ``ContextVar``: изоляция между потоками и
    asyncio-задачами.
    """  # noqa: RUF002

    __slots__ = ("_defaults", "_lock", "_var")

    def __init__(self, /, **defaults: bool) -> None:
        self._lock = RLock()
        self._defaults: dict[str, bool] = {str(k): bool(v) for k, v in defaults.items()}
        self._var: ContextVar[dict[str, bool]] = ContextVar(
            f"turboprint_flags_{id(self)}",
            default=self._defaults,
        )

    # ----- reading -----------------------------------------------------
    def get(self, name: str, default: bool | None = None) -> bool:  # noqa: FBT001
        current = self._var.get()
        if name in current:
            return current[name]
        value = self._defaults.get(name, False) if default is None else bool(default)
        # ленивая регистрация: флаг попадает в словарь c default-значением
        self._var.set({**current, name: value})
        return value

    def is_enabled(self, name: str, default: bool | None = None) -> bool:  # noqa: FBT001
        return self.get(name, default)

    def items(self) -> dict[str, bool]:
        return dict(self._var.get())

    def keys(self) -> list[str]:
        return list(self._var.get().keys())

    # ----- writing -----------------------------------------------------
    def set(self, name: str, value: bool = True) -> None:  # noqa: FBT001, FBT002
        current = self._var.get()
        self._var.set({**current, name: bool(value)})

    def update(self, **flags: bool) -> None:
        if not flags:
            return
        current = self._var.get()
        self._var.set({**current, **{k: bool(v) for k, v in flags.items()}})

    def register(self, name: str, default: bool = False) -> None:  # noqa: FBT001, FBT002
        """Пред-регистрация дефолта без записи в текущий контекст."""
        with self._lock:
            self._defaults.setdefault(name, bool(default))

    def remove(self, name: str) -> None:
        current = self._var.get()
        if name not in current:
            return
        new = dict(current)
        del new[name]
        self._var.set(new)

    def clear(self) -> None:
        self._var.set({})

    # ----- dunder ------------------------------------------------------
    def __contains__(self, name: str) -> bool:
        return name in self._var.get()

    def __getitem__(self, name: str) -> bool:
        return self.get(name)

    def __len__(self) -> int:
        return len(self._var.get())

    def __bool__(self) -> bool:
        return bool(self._var.get())

    def __str__(self) -> str:
        return self.__class__.__name__

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(flags={self._var.get()!r})"

    # ----- temporary ---------------------------------------------------
    @contextmanager
    def temporary(
        self,
        *names: str,
        replace: bool = False,
        **flags: bool,
    ) -> Generator[None, Any]:
        """``temporary("dbg")`` → +dbg=True; ``temporary(dbg=True)`` → merge;
        ``temporary(dbg=True, replace=True)`` → заменить весь набор."""
        current = self._var.get()
        if replace:
            new = {str(k): bool(v) for k, v in flags.items()}
        else:
            new = {
                **current,
                **dict.fromkeys(names, True),
                **{k: bool(v) for k, v in flags.items()},
            }
        token = self._var.set(new)
        try:
            yield
        finally:
            self._var.reset(token)

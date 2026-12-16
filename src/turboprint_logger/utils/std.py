from __future__ import annotations

import sys
from locale import getlocale
from typing import TextIO

from colorama import Fore

from turboprint_logger.translate import t

__all__ = ("write_error",)

_LOCALE = getlocale()[0] or "en"


def write_error(key: str, end: str = "\n", *, stream: TextIO | None = None) -> None:
    if not stream or stream.closed:
        stream = sys.stderr
    if not stream.closed:
        stream.write(Fore.RED + t(key, _LOCALE) + Fore.RESET + end)

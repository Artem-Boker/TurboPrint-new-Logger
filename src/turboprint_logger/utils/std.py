from __future__ import annotations

import sys
from typing import TextIO

from colorama import Fore

from turboprint_logger.translate import t

__all__ = ("write_error", "write_error_message")


def write_error(
    key: str,
    /,
    end: str = "\n",
    *,
    stream: TextIO | None = None,
    **kwargs: object,
) -> None:
    write_error_message(t(key, **kwargs), end, stream=stream)


def write_error_message(
    message: str, end: str = "\n", *, stream: TextIO | None = None
) -> None:
    if not stream or stream.closed:
        stream = sys.stderr
    if not stream.closed:
        stream.write(Fore.RED + message + Fore.RESET + end)

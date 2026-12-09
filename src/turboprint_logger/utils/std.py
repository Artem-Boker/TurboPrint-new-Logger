from __future__ import annotations

import sys
from typing import TextIO

from colorama import Fore

__all__ = ("write_error",)


def write_error(message: str, end: str = "\n", *, stream: TextIO | None = None) -> None:
    if not stream or stream.closed:
        stream = sys.stderr
    if not stream.closed:
        stream.write(Fore.RED + message + Fore.RESET + end)

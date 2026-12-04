from __future__ import annotations

from sys import stderr as default_error
from typing import TextIO

from colorama import Fore

__all__ = ("write_error",)


def write_error(
    message: str, end: str = "\n", *, stream: TextIO = default_error
) -> None:
    if stream.closed:
        stream = default_error
    if not stream.closed:
        stream.write(Fore.RED + message + end + Fore.RESET)

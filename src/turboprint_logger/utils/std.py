from __future__ import annotations

__all__ = ()
from sys import stderr as default_error
from typing import TextIO


def write_error(message: str, *, stream: TextIO = default_error) -> None:
    if stream.closed:
        stream = default_error
    if not stream.closed:
        stream.write(message)

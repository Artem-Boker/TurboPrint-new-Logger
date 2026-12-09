from __future__ import annotations

from itertools import batched
from typing import Annotated

from colorama import Style
from rich.table import Column, Table, Text
from typer import Option, Typer

from turboprint_logger.cli.base import console
from turboprint_logger.core.levels import Level

__all__ = ("app",)

app = Typer(help="все уровни")


@app.callback(invoke_without_command=True)
def levels(
    *,
    columns: Annotated[int, Option(help="количество столбцов")] = 3,
) -> None:
    table = Table(
        *[
            col
            for _ in range(columns)
            for col in (
                Column(justify="center", vertical="middle"),
                Column(justify="left", vertical="middle"),
                Column(justify="right", vertical="middle", highlight=True),
                Column(),
            )
        ],
        show_header=False,
        box=None,
        border_style=None,
    )

    for group in batched(Level.standard_levels(), columns, strict=False):
        row: list[str | Text] = []
        for level in group:
            if row:
                row.append("|")
            row.extend(
                (
                    level.emoji or "",
                    Text.from_ansi(f"{level.color}{level.name}{Style.RESET_ALL}"),
                    str(level.value),
                )
            )
        table.add_row(*row)

    console.print(table)

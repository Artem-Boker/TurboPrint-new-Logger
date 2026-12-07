from __future__ import annotations

from itertools import batched
from typing import Annotated

from colorama import Style
from rich.console import Console
from rich.table import Column, Table
from rich.text import Text
from typer import Option, Typer

from turboprint_logger import Level

__all__ = ("app", "levels")

app = Typer(help="вывод уровней")
console = Console()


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

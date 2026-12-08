from __future__ import annotations

from itertools import batched
from typing import Annotated

from colorama import Style
from rich.console import Console
from rich.table import Column, Table
from rich.text import Text
from typer import Option, Typer

from turboprint_logger import (
    Level,
    filters,
    formatters,
    get_container,
    handlers,
    processors,
)

__all__ = ("app", "levels")

app = Typer(help="вывод демонстарции работы")
console = Console()


@app.command(help="вывод всех уровней")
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


@app.command(help="вывод порядка обработки записи")
def processing() -> None:
    container = get_container()
    container.globals.level.set(Level.NOTSET)
    container.globals.formatter.set(formatters.PlainFormatter())
    container.globals.processors.add(
        processors.CallbackProcessor(
            on_start=lambda _: console.print(
                "[green]start[/green] [cyan]global[/cyan] processor"
            ),
            on_end=lambda _: console.print(
                "[red]end[/red] [cyan]global[/cyan] processor"
            ),
        )
    )
    container.globals.handlers.add(
        handlers.CallbackHandler(lambda _: console.print("[cyan]global[/cyan] handler"))
    )
    container.globals.filters.add(
        filters.CallbackFilter(
            lambda _: (True, console.print("[cyan]global[/cyan] filter"))[0]
        )
    )

    logger = container.get_logger()
    logger.level.set(Level.NOTSET)
    logger.formatter.set(formatters.PlainFormatter())
    logger.processors.add(
        processors.CallbackProcessor(
            on_start=lambda _: console.print(
                "[green]start[/green] [blue]logger[/blue] processor"
            ),
            on_end=lambda _: console.print(
                "[red]end[/red] [blue]logger[/blue] processor"
            ),
        )
    )
    logger.handlers.clear()
    logger.handlers.add(
        handlers.CallbackHandler(lambda _: console.print("[blue]logger[/blue] handler"))
    )
    logger.filters.add(
        filters.CallbackFilter(
            lambda _: (
                True,
                console.print("[blue]logger[/blue] filter"),
                console.print("[yellow]add metrics[/yellow]"),
            )[0]
        )
    )
    logger.info("test")

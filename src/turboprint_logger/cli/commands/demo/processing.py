from __future__ import annotations

from typer import Typer

from turboprint_logger import filters, formatters, get_container, handlers, processors
from turboprint_logger.cli.base import console
from turboprint_logger.core.levels import Level

__all__ = ("app",)

app = Typer(help="порядок обработки записей")


@app.callback(invoke_without_command=True)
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

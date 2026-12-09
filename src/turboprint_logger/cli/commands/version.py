from __future__ import annotations

from typer import Typer

from turboprint_logger import __version__ as tp_version
from turboprint_logger.cli import __version__ as cli_version
from turboprint_logger.cli.base import console

__all__ = ("app", "version")

app = Typer(help="версия библиотеки")


@app.callback(invoke_without_command=True)
def version() -> None:
    console.print("[bold green]TurboPrint-Logger[/bold green]")
    console.print(f"version: [bold cyan]{tp_version}[/bold cyan]")
    console.print(f"CLI version: [bold cyan]{cli_version}[/bold cyan]")

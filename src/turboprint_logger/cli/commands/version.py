from __future__ import annotations

from rich.console import Console
from typer import Typer

from turboprint_logger import __version__

__all__ = ("app", "version")

app = Typer(help="вывод версии")
console = Console()


@app.callback(invoke_without_command=True)
def version() -> None:
    console.print(f"TurboPrint-Logger: [bold]{__version__}[/bold]")

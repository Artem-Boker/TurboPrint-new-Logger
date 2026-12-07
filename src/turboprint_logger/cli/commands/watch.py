from __future__ import annotations

from rich.console import Console
from typer import Typer

__all__ = ("app", "watch")

app = Typer(help="просмотр дерева зависимостей")
console = Console()


@app.callback(invoke_without_command=True)
def watch() -> None:
    console.print("to be continued...")

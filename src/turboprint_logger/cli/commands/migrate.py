from __future__ import annotations

from typing import Annotated, Literal

from rich.console import Console
from typer import Argument, Typer

__all__ = ("app", "migrate")
type _INTEGRATIONS = Literal["logging"]

app = Typer(help="мигрирование конфигурации")
console = Console()


@app.callback(invoke_without_command=True)
def migrate(
    *, integration: Annotated[_INTEGRATIONS, Argument(help="библиотека мигрирования")]
) -> None:
    console.print(integration)
    console.print("to be continued...")

from __future__ import annotations

from turboprint_logger.exceptions.base import LibraryImportError

__all__ = ("start",)


class Main:
    def __init__(self) -> None:
        try:
            import rich  # pyright: ignore[reportMissingImports] # noqa: F401, PLC0415
            import typer  # pyright: ignore[reportMissingImports] # noqa: PLC0415
        except ImportError as exc:
            msg = "cli extra libraries is not installed"
            raise LibraryImportError(msg) from exc
        self.Typer = typer.Typer

    def start(self) -> None:
        from turboprint_logger.cli import commands  # noqa: PLC0415
        from turboprint_logger.cli.base import register_commands  # noqa: PLC0415

        self.app = self.Typer(
            invoke_without_command=True,
            no_args_is_help=True,
            rich_markup_mode="rich",
            pretty_exceptions_enable=True,
        )
        register_commands(commands, self.app)
        self.app()


def start() -> None:
    main = Main()
    main.start()


if __name__ == "__main__":
    start()

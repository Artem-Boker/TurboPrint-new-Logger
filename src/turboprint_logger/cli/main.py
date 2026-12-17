from __future__ import annotations

from turboprint_logger.exceptions.base import LibraryImportError
from turboprint_logger.translate import t

__all__ = ("start",)


class Main:
    def __init__(self) -> None:
        try:
            import rich  # pyright: ignore[reportMissingImports] # ruff: ignore[unused-import, import-outside-top-level]
            import typer  # pyright: ignore[reportMissingImports] # ruff: ignore[import-outside-top-level]
        except ImportError as exc:
            msg = t("cli.extra_not_installed")
            raise LibraryImportError(msg) from exc
        self.Typer = typer.Typer

    def start(self) -> None:
        from turboprint_logger.cli import commands  # ruff: ignore[import-outside-top-level]
        from turboprint_logger.cli.base import register_commands  # ruff: ignore[import-outside-top-level]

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

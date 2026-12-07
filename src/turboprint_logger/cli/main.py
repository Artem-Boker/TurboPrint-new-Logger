from __future__ import annotations

from turboprint_logger.exceptions.base import LibraryImportError

__all__ = ("main",)


def main() -> None:
    try:
        import rich  # pyright: ignore[reportMissingImports] # noqa: F401, PLC0415  # ty: ignore[import-not-found]
        import typer  # pyright: ignore[reportMissingImports] # noqa: F401, PLC0415  # ty: ignore[import-not-found]
    except ImportError as exc:
        msg = "cli extra libraries is not installed"
        raise LibraryImportError(msg) from exc
    from turboprint_logger.cli._app import app  # noqa: PLC0415

    app()


if __name__ == "__main__":
    main()

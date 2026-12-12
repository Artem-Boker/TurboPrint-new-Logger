# Разработка

```bash
uv sync --all-groups
```

| Сессия               | Что делает                        |
| -------------------- | --------------------------------- |
| `nox -s tests`       | pytest                            |
| `nox -s lints`       | `ruff check`, `ty check`          |
| `nox -s formats`     | `ruff check --fix`, `ruff format` |
| `nox -s check_format`| проверка без правок               |
| `nox -s security`    | detect-secrets, bandit, pip-audit |
| `nox -s builds`      | сборка в `dist/`                  |
| `nox -s docs`        | Sphinx                            |
| `nox -s clean`       | очистка                           |

`nox` без аргументов запускает всё, кроме `check_format`.

Сейчас часть сессий не готова: каталога `tests/` нет; для `docs` нужны `docs/conf.py`
и расширение для Markdown (например, `myst-parser`); `builds` вызывает команду
`build`, которой нет в группе `builds`.

## Скрипты `dev/`

- `test-project.py` — проверки `__future__`, `__all__`, импортов и запуск ruff.
  Запуск ruff идёт с `--fix`, то есть **изменяет файлы**.
- `project-tree.py` — дерево проекта.
- `zip-project.ps1` — упаковка проекта.

## Структура

```text
src/turboprint_logger/
├── core/          Logger, Container, Config, Level, Record, плагины
├── interfaces/    Handler, Filter, Formatter, Processor
├── handlers/  formatters/  filters/  processors/
├── decorators/    timed, retry, event, deprecated
├── managers/      состояние логгера, ConfigManager
├── integrations/  адаптер logging
├── cli/  exceptions/  utils/
```

Ошибки внутри библиотеки выводятся через `utils.std.write_error`.

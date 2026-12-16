# Разработка

```bash
uv sync --all-groups --all-extras
```

## Сессии nox

| Сессия                | Что делает                        |
| --------------------- | --------------------------------- |
| `nox -s tests`        | pytest                            |
| `nox -s lints`        | `ruff check`, `ty check`          |
| `nox -s formats`      | `ruff check --fix`, `ruff format` |
| `nox -s check_format` | проверка без правок               |
| `nox -s security`     | detect-secrets, bandit, pip-audit |
| `nox -s builds`       | сборка в `dist/`                  |
| `nox -s docs`         | Sphinx                            |
| `nox -s clean`        | очистка                           |

`nox` без аргументов запускает всё, кроме `check_format`.

Пока не готовы:

- `tests` — каталога `tests/` нет;
- `docs` — нужны `docs/conf.py` и расширение для Markdown (`myst-parser`);
- `builds` — вызывает команду `build`, которой нет в группе `builds`.

## Скрипты `dev/`

- `test-project.py` — проверки `__future__`, `__all__`, импортов и запуск ruff.
  Он **изменяет файлы**: дописывает `__all__` и запускает `ruff check --fix`.
- `project-tree.py` — дерево проекта.
- `zip-project.ps1` — обновляет зависимости, запускает проверки и упаковывает
  проект. Нужны `uv`, `nox`, `repomix`, `7z`; `uv.lock` при этом меняется.

## Структура

```text
src/turboprint_logger/
├── core/          Logger, Container, Config, Level, Record, плагины
├── interfaces/    Handler, Filter, Formatter, Processor
├── handlers/  formatters/  filters/  processors/
├── decorators/    timed, retry, event, deprecated
├── managers/      состояние логгера, ConfigManager
├── integrations/  адаптер logging
└── cli/  exceptions/  utils/
```

## Соглашения

- Внутренние ошибки выводятся через `utils.std.write_error`, а не напрямую в
  `sys.stderr`.
- Публичные имена модуля перечисляются в `__all__`.

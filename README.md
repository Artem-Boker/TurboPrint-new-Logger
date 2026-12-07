# TurboPrint-logger

Потокобезопасная библиотека логирования для Python с цветным выводом, эмодзи в уровнях,
иерархией логгеров, фильтрами, процессорами, ротацией файлов и конфигурацией из JSON/YAML.

- Python **3.14+**
- Лицензия: MIT
- Репозиторий: <https://github.com/Artem-Boker/TurboPrint-logger>

## Возможности

- 18 встроенных уровней (от `TRACE` до `EMERGENCY`) и регистрация собственных
- Иерархия логгеров по имени через точку (`app.db` → `app` → `root`)
- Обработчики: консоль, файл, ротация по размеру/строкам и по времени, буферизация, маршрутизация, callback
- Форматтеры: шаблонный, JSON, plain, regex, callable
- 14 фильтров и 4 процессора (в том числе маскирование секретов)
- Контекст, теги и флаги на уровне логгера и отдельной записи
- Декораторы `@timed`, `@retry`, `@event`, `@deprecated` (sync и async)
- Контейнеры: изолированные наборы логгеров с общими настройками по умолчанию
- Конфигурация из `.json` / `.yaml` с автоперезагрузкой
- CLI (`turboprint` / `tp`, extra `cli`)

## Быстрый старт

```bash
pip install "TurboPrint-logger[all]"
```

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)   # по умолчанию порог — INFO

log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.warning("Диск почти заполнен")
log.error("Не удалось подключиться к БД")
```

## CLI

Необязательный extra `cli` (`rich`, `typer`) ставит консольные команды `turboprint`
и короткий алиас `tp`:

```bash
pip install "TurboPrint-logger[cli]"

turboprint version            # версия библиотеки
turboprint levels             # таблица уровней (эмодзи, цвет, значение)
```

## Документация

Полная документация — в папке [`docs/`](docs/index.md):

| Раздел                                          | О чём                                                     |
| ----------------------------------------------- | --------------------------------------------------------- |
| [Установка](docs/installation.md)               | PyPI, extras (`json`, `config`, `cli`), проверка          |
| [Быстрый старт](docs/quickstart.md)             | первые логи, аргументы методов, файловый обработчик       |
| [Уровни](docs/levels.md)                        | 18 встроенных уровней и регистрация своих                 |
| [Логгеры](docs/loggers.md)                      | иерархия, propagation, clone, метрики                     |
| [Контейнеры](docs/containers.md)                | изолированные наборы логгеров и значения по умолчанию     |
| [Обработчики](docs/handlers.md)                 | консоль, файл, ротация, буферизация, routing, callback    |
| [Форматтеры](docs/formatters.md)                | Simple, JSON, plain, regex, callable                      |
| [Фильтры](docs/filters.md)                      | 14 встроенных фильтров и композиция                       |
| [Процессоры](docs/processors.md)                | маскирование секретов, подстановка, работа с полями       |
| [Контекст, теги и флаги](docs/context.md)       | общий и временный контекст, теги, флаги                   |
| [Декораторы](docs/decorators.md)                | `@timed`, `@retry`, `@event`, `@deprecated`               |
| [Конфигурация](docs/configuration.md)           | JSON/YAML-файлы, автоперезагрузка                         |
| [Интеграции](docs/integrations.md)              | адаптер стандартного `logging`                            |
| [CLI](docs/cli.md)                              | команды `version` и `levels`                              |
| [Разработка](docs/development.md)               | uv, nox-сессии, структура пакета, устройство Logger       |
| [Миграция](docs/migration.md)                   | переход со стандартного `logging`                         |
| [Шаблоны](docs/templates/index.md)              | каркасы для своих Handler/Filter/Formatter/Processor      |
| [Changelog](CHANGELOG.md)                       | история версий                                            |

## Разработка

Проект собирается через [uv](https://docs.astral.sh/uv/) и управляется сессиями [nox](https://nox.thea.codes/).

```bash
uv sync --all-groups

nox -s tests    # pytest
nox -s lints    # ruff check + ty
nox -s formats  # ruff check --fix + ruff format
nox -s docs     # Sphinx (нужна папка docs/)
```

Без аргументов `nox` запускает: `clean`, `security`, `lints`, `formats`, `tests`, `builds`, `docs`.

## Лицензия

MIT

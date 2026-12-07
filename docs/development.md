# Разработка

Проект собирается через [uv](https://docs.astral.sh/uv/) и управляется сессиями
[nox](https://nox.thea.codes/).

## Установка окружения

```bash
uv sync --all-groups
```

Группы зависимостей (`pyproject.toml`): `builds`, `dev`, `docs`, `formats`,
`lints`, `security`, `tests`, `types`.

## Сессии nox

```bash
nox -s tests         # pytest
nox -s lints         # ruff check + ty
nox -s formats       # ruff check --fix + ruff format
nox -s check_format  # проверка форматирования без правок
nox -s security      # detect-secrets, bandit, pip-audit
nox -s builds        # сборка в dist/
nox -s docs          # Sphinx (нужна папка docs/)
nox -s clean         # очистка кэшей и артефактов
```

Без аргументов `nox` запускает: `clean`, `security`, `lints`, `formats`,
`tests`, `builds`, `docs`.

## Тесты напрямую

```bash
uv run pytest
```

Стек: `pytest`, `pytest-mock`, `pytest-timeout`, `pytest-random-order`,
`pytest-sugar`, `pytest-instafail`, `pytest-emoji`.

## Структура пакета

```
src/turboprint_logger/
├── core/          # Logger, Container, Config, Level, Record, плагины
├── handlers/      # обработчики
├── formatters/    # форматтеры
├── filters/       # фильтры
├── processors/    # процессоры
├── decorators/    # timed, retry, event, deprecated
├── managers/      # менеджеры уровня, контекста, тегов, флагов, метрик, конфигурации
├── integrations/  # интеграции
├── interfaces/    # базовые интерфейсы Handler, Filter, Formatter, Processor
├── exceptions/    # иерархия исключений
└── utils/
```

### Устройство Logger

`Logger` собран из mixin'ов в `core/logger/`:

| Модуль             | Что содержит                                                         |
| ------------------ | -------------------------------------------------------------------- |
| `base.py`          | класс `Logger` (синглтон), фабрика `get_logger` / `_create`, `clone` |
| `levels.py`        | `log`, `debug`, `info`, `warning`, `error`, `critical`, `exception`  |
| `processing.py`    | конвейер: сборка `Record`, процессоры → фильтры → обработчики        |
| `lifecycle.py`     | `configure`, `flush`, `shutdown`                                     |
| `introspection.py` | применение `Config` к состоянию логгера                              |

## Релизы

Версии — [semver](http://semver.org/spec/v2.0.0.html), изменения фиксируются в
`CHANGELOG.md` по формату [Keep a Changelog](http://keepachangelog.com/en/1.0.0/).

## Дорожная карта

Актуальные планы — в [ROADMAP.md](https://github.com/Artem-Boker/TurboPrint-logger/blob/main/ROADMAP.md).

## Лицензия

MIT

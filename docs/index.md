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
```

Подробнее — [Быстрый старт](quickstart.md).

## Содержание

```{toctree}
:maxdepth: 2
:caption: Содержание

installation
quickstart
levels
loggers
containers
handlers
formatters
filters
processors
context
decorators
configuration
integrations
cli
templates/index
development
migration
changelog
```

## Лицензия

MIT

# Быстрый старт

## Первые логи

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)   # по умолчанию порог — INFO

log.debug("Отладочное сообщение")
log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.warning("Диск почти заполнен")
log.error("Не удалось подключиться к БД")
```

> **Важно.** Порог уровня по умолчанию — `Level.INFO`, поэтому `debug` ничего не
> выведет, пока вы не понизите уровень (`log.level.set(...)`) или не измените
> значение по умолчанию для контейнера (см. [Контейнеры](containers.md)).

## Аргументы методов

Методы `debug`, `info`, `warning`, `error`, `critical`, `exception` и универсальный
`log(level, message)` принимают одинаковые именованные аргументы:

| Аргумент         | Тип               | Назначение                                     |
| ---------------- | ----------------- | ---------------------------------------------- |
| `tags`           | `list[str]`       | теги записи                                    |
| `flags`          | `dict[str, bool]` | флаги записи                                   |
| `context`        | `dict[str, Any]`  | произвольные данные                            |
| `exception_info` | `ExcInfo`         | информация об исключении (кроме `exception()`) |

`log.exception("...")` пишет на уровне `ERROR` и подставляет текущее исключение.

Остальные уровни (`TRACE`, `SUCCESS`, `NOTICE` и т. д.) вызываются через `log()`:

```python
log.log(Level.SUCCESS, "Миграция завершена")
```

## Добавим файловый обработчик

```python
from turboprint_logger.formatters import JSONFormatter
from turboprint_logger.handlers import RotatingFileHandler, StreamHandler

log.handlers.add(
    StreamHandler(level=Level.INFO),
    RotatingFileHandler(
        "logs/app.log",
        formatter=JSONFormatter(exclude=["frame"]),
        max_bytes=5_000_000,
        backup_count=5,
    ),
)
```

## Завершение работы

Файловые обработчики буферизуют записи. В конце работы программы:

```python
log.flush()       # сбросить буферы обработчиков
log.shutdown()    # сбросить, закрыть обработчики, отключить логгер
```

## Что дальше

- [Уровни](levels.md) — все 18 встроенных уровней и свои
- [Логгеры](loggers.md) — иерархия, клоны, метрики
- [Обработчики](handlers.md) — консоль, файлы, ротация
- [Конфигурация](configuration.md) — JSON/YAML-файлы

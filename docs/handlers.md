# Обработчики

Обработчики решают, **куда** попадает запись: консоль, файл, сеть, ваша функция.

## Добавление

```python
from turboprint_logger import Level, get_logger
from turboprint_logger.formatters import JSONFormatter
from turboprint_logger.handlers import RotatingFileHandler, StreamHandler

log = get_logger("app")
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

Управление набором:

```python
log.handlers.get()             # кортеж обработчиков
log.handlers.remove(handler)   # удалить (True, если был)
log.handlers.clear()           # удалить все
```

## Встроенные обработчики

| Класс                      | Назначение                                                                       |
| -------------------------- | -------------------------------------------------------------------------------- |
| `StreamHandler`            | вывод в поток (по умолчанию консоль)                                             |
| `BufferedStreamHandler`    | вывод в поток с буфером (`buffer_size`, `flush_interval`)                        |
| `FileHandler`              | запись в файл (`buffer_size`, `flush_interval`, `truncate_on_open`, `separator`) |
| `RotatingFileHandler`      | ротация по `max_bytes` и/или `max_lines`, `backup_count`, сжатие `compress=True` |
| `TimedRotatingFileHandler` | ротация по времени: `when` = `S`, `M`, `H`, `D`, `MIDNIGHT`, `W` и `interval`    |
| `RoutedHandler`            | направляет записи в разные обработчики по условиям `(predicate, handler)`        |
| `CallbackHandler`          | передаёт запись в вашу функцию                                                   |
| `NullHandler`              | ничего не делает                                                                 |

`RotatingFileHandler` требует хотя бы один из параметров `max_bytes` / `max_lines`.

## Роутинг записей

`RoutedHandler` — выбор обработчика по условию:

```python
from turboprint_logger.handlers import CallbackHandler, FileHandler, RoutedHandler
from turboprint_logger import Level

errors = FileHandler("logs/errors.log")
debug  = CallbackHandler(lambda record: print(record.message))

router = RoutedHandler(
    (lambda r: r.level.value >= Level.ERROR.value, errors),
    (lambda r: True, debug),
)
log.handlers.add(router)
```

## У каждого обработчика

- свой `level` — записи ниже порога не попадают в обработчик;
- свой `formatter` — если не задан, используется форматтер логгера;
- свои `filters` — фильтруют записи внутри обработчика.

## Буферизация

Файловые обработчики сбрасывают буфер по таймеру (`flush_interval`, по умолчанию
60 с), по `flush()` и при закрытии. В конце работы программы вызывайте
`log.shutdown()` или `container.shutdown()`, чтобы не потерять последние записи.

## Свой обработчик

Обработчики создаются от `Handler` (или `AsyncHandler`) — см.
[Шаблоны: interfaces → handlers](templates/interfaces/handlers.md).

## Стандартный `logging`

Чтобы записи стандартного `logging` попадали в turboprint-обработчики, используйте
адаптер — см. [Интеграции](integrations.md).

# Обработчики

```python
from turboprint_logger import Level
from turboprint_logger.handlers import StreamHandler

handler = StreamHandler(level=Level.WARNING)
log.handlers.add(handler)
log.handlers.get()
log.handlers.remove(handler)   # не закрывает обработчик
```

У каждого есть `level`, `formatter` (иначе берётся форматтер логгера) и `filters`.
Ошибка одного обработчика выводится в `stderr` и не мешает остальным.

> Цветной форматтер по умолчанию принадлежит стандартному `StreamHandler`, а не
> логгеру. `log.formatter.set(...)` на него не влияет: добавив свой обработчик или
> заменив формат, сначала вызовите `log.handlers.clear()`.

## Список

| Класс                      | Параметры помимо `level`, `formatter`, `filters`                                |
| -------------------------- | ------------------------------------------------------------------------------- |
| `StreamHandler`            | `stream=sys.stdout`                                                             |
| `BufferedStreamHandler`    | `stream`, `buffer_size=1000`, `flush_interval=60`                               |
| `FileHandler`              | `file_path`, `separator`, `buffer_size`, `flush_interval`, `encoding`, `truncate_on_open` |
| `RotatingFileHandler`      | `file_path`, `max_bytes`, `max_lines`, `backup_count=0`, `compress=True`        |
| `TimedRotatingFileHandler` | `file_path`, `when="H"`, `interval=1`, `backup_count=0`, `compress=True`        |
| `RoutedHandler`            | `routes`, `default`                                                             |
| `CallbackHandler`          | `callback`, `on_close`                                                          |
| `NullHandler`              | —                                                                               |

Ротирующие обработчики принимают также `separator`, `buffer_size`, `encoding`,
`truncate_on_open`, но не `flush_interval`.

## Файлы

Каталоги создаются автоматически. `buffer_size` передаётся в `open()` как
`buffering` (по умолчанию системный, `1` — построчный). Буфер сбрасывается по таймеру
(60 с), по `flush()` и при закрытии. При ошибке записи файл открывается заново и
запись повторяется.

## Ротация

- `RotatingFileHandler` требует `max_bytes` или `max_lines`. Проверка идёт перед
  записью, поэтому файл может немного превысить лимит.
- Архивы называются `app.1.log.gz`, `app.2.log.gz`; без сжатия — `app.1.log`.
- **`backup_count=0` удаляет текущий файл при ротации без копии.**
- `when`: `S`, `M`, `H`, `D`, `W`, `MIDNIGHT` (полночь UTC). Интервал отсчитывается
  от создания обработчика. Параметр `interval` сейчас не учитывается.

## Маршрутизация

```python
from turboprint_logger.handlers import CallbackHandler, FileHandler, RoutedHandler

router = RoutedHandler(
    [(lambda r: r.level.value >= Level.ERROR.value, FileHandler("logs/errors.log"))],
    default=CallbackHandler(lambda r: print(r.message)),
)
log.handlers.add(router)
```

Срабатывает первый подходящий маршрут. `level` и `filters` **вложенных**
обработчиков не проверяются: вызывается сразу `emit`.

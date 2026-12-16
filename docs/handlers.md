# Обработчики

Обработчик решает, куда отправить запись.

```python
from turboprint_logger import Level
from turboprint_logger.handlers import StreamHandler

handler = StreamHandler(level=Level.WARNING)
log.handlers.add(handler)
log.handlers.get()
log.handlers.remove(handler)    # только убирает из списка
handler.close()                 # закрывать нужно явно
```

У каждого есть `level`, `formatter` и `filters`. Без своего `formatter` берётся
форматтер логгера. Ошибка одного обработчика выводится в `stderr` и не мешает
остальным.

> Цвет задан форматтером стандартного `StreamHandler`, а не логгера, поэтому
> `log.formatter.set(...)` на него не влияет. Чтобы сменить формат, выполните
> `log.handlers.clear()` и добавьте свой обработчик.

## Обзор

| Класс                      | Параметры (кроме `level`, `formatter`, `filters`)                   |
| -------------------------- | ------------------------------------------------------------------- |
| `StreamHandler`            | `stream=sys.stdout`, `end="\n"`                                     |
| `BufferedStreamHandler`    | `stream`, `buffer_size=1000`, `flush_interval=60`                   |
| `FileHandler`              | `file_path`, `separator`, `buffer_size`, `flush_interval=60`, `encoding="utf-8"`, `truncate_on_open` |
| `RotatingFileHandler`      | `file_path`, `max_bytes`, `max_lines`, `backup_count=0`, `compress=True` |
| `TimedRotatingFileHandler` | `file_path`, `when="H"`, `interval=1`, `backup_count=0`, `compress=True` |
| `RoutedHandler`            | `routes`, `default`                                                 |
| `CallbackHandler`          | `callback`, `on_close`                                              |
| `NullHandler`              | —                                                                   |

Ротирующие обработчики принимают также `separator`, `buffer_size`, `encoding` и
`truncate_on_open`, но не `flush_interval`.

## Потоки

`StreamHandler` пишет сразу и не вызывает `flush` после каждой записи.

`BufferedStreamHandler` копит `buffer_size` **записей** и выводит их разом; также
сбрасывает буфер каждые `flush_interval` секунд, по `flush()` и `close()`.

## Файлы

Каталоги создаются автоматически. `buffer_size` передаётся в `open()` как
`buffering`: не задан — системный буфер, `1` — построчный, больше — размер в
байтах. Файловый буфер `FileHandler` сбрасывается по таймеру, по `flush()` и при
закрытии. При ошибке записи файл открывается заново и запись повторяется.

```python
from turboprint_logger.handlers import FileHandler

errors = FileHandler("logs/errors.log", level=Level.ERROR, buffer_size=1)
log.handlers.add(errors)
```

> После `close()` новая запись снова открывает файл. При `truncate_on_open=True`
> это **стирает** содержимое.

## Ротация по размеру

```python
from turboprint_logger.handlers import RotatingFileHandler

log.handlers.add(
    RotatingFileHandler("logs/app.log", max_bytes=1_000_000, backup_count=3)
)
```

- Нужен хотя бы один из `max_bytes`, `max_lines`.
- Проверка идёт перед записью, поэтому файл может немного превысить лимит.
- Архивы: `app.1.log.gz` (новейший), `app.2.log.gz`; без сжатия — `app.1.log`.
- **При `backup_count=0` текущий файл удаляется без копии.**
- Избегайте лишних точек в имени: `my.svc.log` архивируется как `my.1.svc.log`.

## Ротация по времени

```python
from turboprint_logger.handlers import TimedRotatingFileHandler

log.handlers.add(
    TimedRotatingFileHandler("logs/daily.log", when="MIDNIGHT", backup_count=7)
)
```

`when`: `S`, `M`, `H`, `D`, `W`, `MIDNIGHT` (полночь UTC). Для всех, кроме
`MIDNIGHT`, отсчёт идёт от создания обработчика. Ротация происходит при очередной
записи. Параметр `interval` **не учитывается**. Архивы нумеруются так же, как выше,
без даты в имени; `backup_count=0` тоже удаляет файл.

## Маршрутизация

```python
from turboprint_logger.handlers import CallbackHandler, FileHandler, RoutedHandler

router = RoutedHandler(
    [(lambda r: r.level.value >= Level.ERROR.value, FileHandler("logs/err.log"))],
    default=CallbackHandler(lambda r: print(r.message)),
)
log.handlers.add(router)
```

Срабатывает первый подходящий маршрут. `level` и `filters` вложенного обработчика
тоже проверяются. `close()` закрывает все вложенные. Передавайте `routes` списком,
а не генератором.

## CallbackHandler

Получает сам `Record` и не форматирует его:

```python
from turboprint_logger.handlers import CallbackHandler

messages: list[str] = []
log.handlers.add(CallbackHandler(lambda r: messages.append(r.message)))
```

Свой класс — по [шаблону](templates/interfaces/handlers.md). Асинхронных
обработчиков в 0.4.1 нет.

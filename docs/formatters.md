# Форматтеры

Форматтер превращает `Record` в строку. Задаётся обработчику
(`formatter=...`) или логгеру (`log.formatter.set(...)`) — тогда им пользуются
обработчики без своего.

```python
from turboprint_logger.formatters import SimpleFormatter
from turboprint_logger.handlers import StreamHandler

log.handlers.clear()
log.handlers.add(
    StreamHandler(
        formatter=SimpleFormatter(
            "[${time}] ${level_emoji} ${logger_name}: ${message}",
            time_format="%H:%M:%S",
            colored=True,
        )
    )
)
```

| Класс               | Что выводит                                       |
| ------------------- | ------------------------------------------------- |
| `SimpleFormatter`   | шаблон `string.Template`                          |
| `JSONFormatter`     | JSON-объект                                       |
| `YAMLFormatter`     | YAML (нужен `PyYAML`)                             |
| `HTMLFormatter`     | HTML: `"table"` или `"pre"`                       |
| `PlainFormatter`    | только сообщение                                  |
| `RegexFormatter`    | сообщение после `pattern.sub(replacement)`        |
| `CallbackFormatter` | результат функции `Record -> str`                 |

## SimpleFormatter

Параметры: `template`, `date_format`, `time_format`, `colored=False`. Шаблон по
умолчанию:

```text
[${date} ${time}] ${logger_name} | ${level_name}: ${message}
```

Переменные: `message`, `level`, `level_name`, `level_value`, `level_emoji`,
`logger`, `logger_name`, `date`, `time`, `datetime`, `sequence_id`, `logger_id`,
`context`, `tags`, `flags`, `file`, `function`, `line`. Дата и время — в UTC.
Неизвестная переменная остаётся в тексте как есть.

## JSON, YAML, HTML

Параметры: `include`, `exclude`, `rename`, `sort_keys`. Имена полей — поля
[`Record`](record.md).

```python
from turboprint_logger.formatters import JSONFormatter

JSONFormatter(include=["message", "level", "date_time"], rename={"message": "msg"})
JSONFormatter(exclude=["frame"])
```

Особенности вывода:

- `context` и `flags` сериализуются **строкой** (`"{'k': 1}"`), а не объектом;
- `level` — строка вида `"ℹ️INFO[50]"`, `logger` — имя;
- `HTMLFormatter("pre")` игнорирует параметры выбора полей.

Значения HTML экранируются, имена полей из `rename` — нет.

## RegexFormatter

```python
from turboprint_logger.formatters import RegexFormatter

RegexFormatter(r"\d{16}", "[карта]")
```

Третий параметр — `flags` модуля `re`.

## CallbackFormatter

```python
from turboprint_logger.formatters import CallbackFormatter

CallbackFormatter(
    lambda r: f"{r.level.name}: {r.message}",
    on_error=lambda r, exc: f"ошибка форматирования: {exc}",
)
```

Без `on_error` при исключении выводится строка `<formatter_error: ...>`.

## Вывод traceback

```python
import traceback

from turboprint_logger.formatters import CallbackFormatter


def with_traceback(record):
    text = f"{record.level.name}: {record.message}"
    if record.exception_info[0] is not None:
        text += "\n" + "".join(traceback.format_exception(*record.exception_info))
    return text


log.handlers.clear()
log.handlers.add(StreamHandler(formatter=CallbackFormatter(with_traceback)))
```

## JSON с настоящими объектами

```python
import json

from turboprint_logger.formatters import CallbackFormatter


def as_json(record):
    return json.dumps(
        {
            "message": record.message,
            "level": record.level.name,
            "context": dict(record.context),
            "flags": dict(record.flags),
        },
        ensure_ascii=False,
        default=str,
    )


log.handlers.clear()
log.handlers.add(StreamHandler(formatter=CallbackFormatter(as_json)))
```

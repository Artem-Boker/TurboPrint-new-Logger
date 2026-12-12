# Форматтеры

Форматтер превращает `Record` в строку.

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

Форматтер логгера (`log.formatter.set(...)`) используется только обработчиками без
своего `formatter`.

| Класс               | Назначение                                        |
| ------------------- | ------------------------------------------------- |
| `SimpleFormatter`   | шаблон `string.Template`                          |
| `JSONFormatter`     | JSON                                              |
| `YAMLFormatter`     | YAML, нужен `PyYAML`                              |
| `HTMLFormatter`     | `"table"` или `"pre"`                             |
| `PlainFormatter`    | только сообщение                                  |
| `RegexFormatter`    | `pattern`, `replacement`, `flags` над сообщением  |
| `CallbackFormatter` | функция `Record -> str`, необязательный `on_error` |

## Переменные SimpleFormatter

`message`, `level`, `level_name`, `level_value`, `level_emoji`, `logger`,
`logger_name`, `date`, `time`, `datetime`, `sequence_id`, `logger_id`, `context`,
`tags`, `flags`, `file`, `function`, `line`. Дата и время — в UTC. Неизвестные
переменные остаются в тексте как есть.

## JSON, YAML, HTML

Общие параметры: `include`, `exclude`, `rename`, `sort_keys`. Имена полей — это поля
`Record`:

`message`, `level`, `logger`, `sequence_id`, `logger_id`, `file`, `function`, `line`,
`frame`, `date_time`, `context`, `tags`, `flags`, `host_name`, `process_id`,
`thread_id`, `exception_info`.

```python
from turboprint_logger.formatters import JSONFormatter

JSONFormatter(include=["message", "level", "date_time"], rename={"message": "msg"})
JSONFormatter(exclude=["frame"])
```

Ограничения: `context` и `flags` сериализуются строкой (`"{'k': 1}"`), а не объектом;
`level` — строка вида `"ℹ️INFO[50]"`. В режиме `HTMLFormatter("pre")` параметры
выбора полей игнорируются.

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

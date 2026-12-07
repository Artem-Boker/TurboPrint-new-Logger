# Форматтеры

Форматтер превращает запись (`Record`) в строку. Форматтер задаётся логгеру
или отдельному обработчику.

## Установка

```python
from turboprint_logger.formatters import SimpleFormatter

log.formatter.set(
    SimpleFormatter(
        template="[${date} ${time}] ${level_emoji}${level_name} ${logger_name}: ${message}",
        colored=True,
    )
)

log.formatter.get()              # текущий форматтер
log.formatter.remove(formatter)  # вернуть значение по умолчанию (SimpleFormatter)
```

## Встроенные форматтеры

| Класс               | Назначение                                               |
| ------------------- | -------------------------------------------------------- |
| `SimpleFormatter`   | шаблон `string.Template`, форматы даты/времени, цвет     |
| `JSONFormatter`     | JSON-строка; `include`, `exclude`, `rename`, `sort_keys` |
| `PlainFormatter`    | только текст сообщения                                   |
| `RegexFormatter`    | замена по регулярному выражению                          |
| `CallableFormatter` | ваша функция `Record -> str`                             |

## SimpleFormatter

Шаблон по умолчанию: `[${date} ${time}] ${logger_name} | ${level_name}: ${message}`.

Доступные переменные:

| Переменная                 | Содержимое               |
| -------------------------- | ------------------------ |
| `message`                  | текст сообщения          |
| `level`                    | объект уровня            |
| `level_name`               | имя уровня               |
| `level_value`              | числовое значение        |
| `level_emoji`              | эмодзи уровня            |
| `logger`                   | объект логгера           |
| `logger_name`              | имя логгера              |
| `date`, `time`, `datetime` | время записи             |
| `sequence_id`              | порядковый номер записи  |
| `logger_id`                | внутренний идентификатор |
| `context`                  | словарь контекста        |
| `tags`, `flags`            | теги и флаги             |
| `file`, `function`, `line` | место вызова             |

## JSONFormatter

Выводит все поля записи (поля, начинающиеся с `_`, пропускаются), включая объект
`frame`. Настроить набор полей:

```python
from turboprint_logger.formatters import JSONFormatter

JSONFormatter(exclude=["frame"])                  # убрать frame
JSONFormatter(include=["message", "level_name"])  # только нужное
JSONFormatter(rename={"message": "msg"})          # переименовать
JSONFormatter(sort_keys=True)
```

Быстрые бэкенды (`orjson`, `msgspec`, `ujson`) ставятся с extra `json`;
без них используется стандартный `json`.

## CallableFormatter

```python
from turboprint_logger.formatters import CallableFormatter

fmt = CallableFormatter(
    lambda record: f"{record.level_name} :: {record.message} {record.context or ''}"
)
log.formatter.set(fmt)
```

## Свой форматтер

Создаётся наследованием `Formatter` — один абстрактный метод `format(record) -> str`.
См. [Шаблоны: interfaces → formatters](templates/interfaces/formatters.md).

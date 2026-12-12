# Фильтры

`filter(record)` возвращает `True`, чтобы запись прошла. Фильтры вешаются на логгер
(`log.filters.add`), обработчик (`filters=[...]`) или контейнер
(`container.globals.filters`). Несколько фильтров объединяются по «И».

| Фильтр                | Параметры                                                      |
| --------------------- | -------------------------------------------------------------- |
| `LevelFilter`         | `level` (минимум), `max_level`, `allowed_levels`               |
| `NameFilter`          | `pattern`, `mode`: `exact`, `startswith`, `endswith`, `contains`, `regex`; `ignorecase` |
| `TagFilter`           | `include` (нужны все), `exclude` (ни одного)                   |
| `FlagFilter`          | `enabled`, `disabled`, `match_all`                             |
| `ContextFilter`       | `ключ=значение / функция / re.Pattern`, `match_all`            |
| `AttributeFilter`     | `value`, `key="message"`, `mode`: `full`, `startswith`, `endswith`, `in` |
| `RegexFilter`         | `pattern`, `key="message"`, `ignorecase`                       |
| `ExceptionFilter`     | `exception_types` (список), `include`                          |
| `TimeFilter`          | `start`, `end` — объекты `datetime.time`                       |
| `SamplingFilter`      | `rate` от 0 до 1                                               |
| `RateLimitFilter`     | `rate`, `per=1.0`, `burst`, `key`                              |
| `CooldownFilter`      | `cooldown` в секундах, `key`                                   |
| `DeduplicationFilter` | `maxsize`, `seconds`; нужен `cachetools`                       |
| `CompositeFilter`     | `*filters`, `all_filters=True` (`False` — «ИЛИ»)               |
| `CallbackFilter`      | функция, `on_error`: `raise`, `pass`, `drop`                   |

## Примеры

```python
from datetime import time

from turboprint_logger.filters import (
    CompositeFilter,
    RegexFilter,
    TagFilter,
    TimeFilter,
)

db = TagFilter(include=["db"])
user = RegexFilter(r"пользователь\s+\w+")

log.filters.add(~TagFilter(include=["health"]))             # НЕ
log.filters.add(CompositeFilter(db, user, all_filters=False))  # ИЛИ
log.filters.add(TimeFilter(start=time(8), end=time(20)))
log.filters.clear()
```

Операторов `&` и `|` нет, есть только `~`.

## Особенности

- Строковый шаблон `RegexFilter` оборачивается в `^...$`. Для поиска подстроки
  передайте `re.compile(...)`.
- `key` может быть `message`, `logger`, `level`, `file`, `function` или ключом
  контекста.
- `TimeFilter` трактует `start`/`end` как локальное время; интервал через полночь
  поддерживается.
- `ExceptionFilter()` без `exception_types` отбрасывает всё.
- Если фильтр выбросил исключение, запись **проходит**, ошибка уходит в `stderr`.
  Для `CallbackFilter` это и есть поведение `on_error="raise"`.

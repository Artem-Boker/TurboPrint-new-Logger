# Фильтры

`filter(record)` возвращает `True`, чтобы запись прошла. Несколько фильтров
объединяются по «И».

| Где добавить                  | На что действует                  |
| ----------------------------- | --------------------------------- |
| `log.filters.add(...)`        | логгер и его потомки              |
| `Handler(filters=[...])`      | один обработчик                   |
| `container.globals.filters`   | все логгеры контейнера            |

## Список

| Фильтр                | Параметры                                                   |
| --------------------- | ----------------------------------------------------------- |
| `LevelFilter`         | `min_level`, `max_level`, `allowed_levels`                  |
| `NameFilter`          | `pattern`, `mode` (обязателен): `exact`, `startswith`, `endswith`, `contains`, `regex`; `ignorecase=True` |
| `TagFilter`           | `include` (нужны все), `exclude` (ни одного)                |
| `FlagFilter`          | `enabled`, `disabled`, `match_all=True`                     |
| `ContextFilter`       | `ключ=значение / функция / re.Pattern`, `match_all=True`    |
| `AttributeFilter`     | `value`, `key="message"`, `mode`: `full`, `startswith`, `endswith`, `in` |
| `RegexFilter`         | `pattern`, `key="message"`, `ignorecase=True`               |
| `ExceptionFilter`     | `exception_types` (список), `include=True`                  |
| `TimeFilter`          | `start`, `end` — `datetime.time`                            |
| `SamplingFilter`      | `rate` от 0 до 1                                            |
| `RateLimitFilter`     | `rate`, `per=1.0`, `burst`, `key`                           |
| `CooldownFilter`      | `cooldown` в секундах, `key` (поле или функция)             |
| `DeduplicationFilter` | `maxsize=1000`, `seconds=1.0`; нужен `cachetools`           |
| `CompositeFilter`     | `*filters`, `all_filters=True` (`False` — «ИЛИ»)            |
| `CallbackFilter`      | функция, `on_error`: `raise`, `pass`, `drop`                |

Поле `key` — это `message`, `logger`, `level`, `file`, `function` или ключ
контекста.

## Примеры

```python
from datetime import time

from turboprint_logger import Level
from turboprint_logger.filters import (
    CompositeFilter,
    ContextFilter,
    LevelFilter,
    RateLimitFilter,
    TagFilter,
    TimeFilter,
)

log.filters.add(~TagFilter(include=["health"]))                  # отрицание
log.filters.add(
    CompositeFilter(                                             # «ИЛИ»
        LevelFilter(min_level=Level.ERROR),
        TagFilter(include=["db"]),
        all_filters=False,
    )
)
log.filters.add(TimeFilter(start=time(8), end=time(20)))
log.filters.add(RateLimitFilter(rate=10, per=1, key="message"))
log.filters.add(ContextFilter(status=lambda s: s is not None and s >= 500))
log.filters.clear()
```

Операторов `&` и `|` нет, есть только `~`.

## Особенности

- **RegexFilter**: строковый шаблон оборачивается в `^...$`. Для поиска подстроки
  передайте `re.compile(...)` (тогда `ignorecase` не применяется).
- **TimeFilter**: `start`/`end` — локальное время; интервал через полночь
  поддерживается.
- **ContextFilter**: отсутствующий ключ даёт `None`; исключение в функции означает
  «не подошло».
- **ExceptionFilter** без `exception_types` отбрасывает всё, а с `include=False` —
  пропускает всё.
- **RateLimitFilter**: ёмкость равна `burst` или `rate`. Если она меньше 1,
  отбрасываются все записи; вместо `rate=0.5` пишите `rate=1, per=2`.
- **CooldownFilter** без `key` использует одну паузу на все записи.
- **DeduplicationFilter** считает повтором совпадение логгера, уровня и сообщения.

## Ошибки в фильтрах

В фильтрах логгера и глобальных исключение выводится в `stderr`, а запись
**проходит**. В `filters` обработчика исключение отменяет вывод этим обработчиком.
`CallbackFilter(on_error="pass" | "drop")` позволяет выбрать поведение явно.

Свой фильтр — по [шаблону](templates/interfaces/filters.md).

# Фильтры

Фильтр решает, пройдёт ли запись дальше: `True` — пропуск, `False` — отбросить.
Фильтры можно вешать на логгер (`log.filters.add(...)`) или на обработчик
(`filters=[...]`).

## Добавление

```python
from turboprint_logger import Level
from turboprint_logger.filters import CompositeFilter, LevelFilter, RateLimitFilter

log.filters.add(
    CompositeFilter(
        LevelFilter(level=Level.INFO),
        RateLimitFilter(rate=10, per=1.0),
    )
)

log.filters.get()             # кортеж фильтров
log.filters.remove(filt)      # удалить (True, если был)
log.filters.clear()           # удалить все
```

## Встроенные фильтры

| Фильтр            | Что делает                                                         |
| ----------------- | ------------------------------------------------------------------ |
| `LevelFilter`     | пропускает по минимальному/максимальному/списку уровней            |
| `NameFilter`      | по имени логгера (режимы и регулярное выражение)                   |
| `TagFilter`       | по тегам: нужны все теги из `include` и нет ни одного из `exclude` |
| `FlagFilter`      | по флагам (`enabled`, `disabled`, `match_all`)                     |
| `ContextFilter`   | по значениям в контексте                                           |
| `AttributeFilter` | по полю записи: `full`, `startswith`, `endswith`, `in`             |
| `RegexFilter`     | по регулярному выражению                                           |
| `ExceptionFilter` | по типам исключений                                                |
| `TimeFilter`      | по времени суток (`start`, `end`)                                  |
| `SamplingFilter`  | пропускает долю записей (`rate` от 0 до 1)                         |
| `RateLimitFilter` | ограничение частоты (token bucket)                                 |
| `CooldownFilter`  | не чаще одного раза за `cooldown` секунд                           |
| `CompositeFilter` | объединяет фильтры по И / ИЛИ                                      |
| `CallableFilter`  | ваша функция `Record -> bool`                                      |

## Примеры

```python
from turboprint_logger.filters import (
    CooldownFilter, RegexFilter, SamplingFilter, TagFilter, TimeFilter
)

log.filters.add(
    RegexFilter(pattern=r"пользователь\s+\w+", use_search=True),
    SamplingFilter(rate=0.5),          # пропускать 50% записей
    CooldownFilter(cooldown=5.0),      # не чаще 1 раза в 5 секунд
)
log.filters.add(TagFilter(include=["db"], exclude=["health"]))
log.filters.add(TimeFilter(start="08:00", end="20:00"))
```

## Инверсия и комбинирование

```python
noisy = RegexFilter(pattern=r"DEBUG")

log.filters.add(~noisy)                 # НЕ noisy
log.filters.add(noisy & tag_filter)     # И
log.filters.add(noisy | tag_filter)     # ИЛИ
```

## Глобальные фильтры

Фильтры контейнера (`container.globals.filters`) применяются к записям всех
логгеров контейнера — см. [Контейнеры](containers.md).

## Свой фильтр

Создаётся наследованием `Filter` — один абстрактный метод `filter(record) -> bool`.
См. [Шаблоны: interfaces → filters](templates/interfaces/filters.md).

# Шаблон: интерфейс менеджеров

Менеджеры живут в `turboprint_logger/managers/` и хранят состояние логгера:
уровень, обработчики, фильтры, контекст и т. д. Все они потокобезопасны
(внутренняя блокировка) и предоставляют одинаковый API.

## Три миксина

Из `managers/_mixins.py`:

| Миксин            | Для чего           | Ключевые методы                                                                      |
| ----------------- | ------------------ | ------------------------------------------------------------------------------------ |
| `CollectionMixin` | наборы объектов    | `get`, `add`, `remove`, `clear`, `copy` + протоколы `len/iter/getitem/contains/bool` |
| `ItemMixin`       | одно значение      | `get`, `set`, `copy`                                                                 |
| `TemporaryMixin`  | временные значения | контекстный менеджер `temporary(...)`                                                |

## Шаблон коллекционного менеджера

```python
from turboprint_logger.managers._mixins import CollectionMixin


class TargetsManager(CollectionMixin[str]): ...
```

Получаете сразу: `add(*items)`, `remove(item)`, `get()`, `clear()`, `copy()`,
`len()`, `in`, индексацию, итерацию и временное состояние через `temporary`.

## Шаблон единичного менеджера

```python
from turboprint_logger.managers._mixins import ItemMixin


class AliasManager(ItemMixin[str]):
    default = "none"   # значение по умолчанию
```

`set(value)`, `get()`, `copy()` — из миксина; `default` — то, что возвращается
до первого `set`.

## Временные значения

`temporary(...)` у всех менеджеров:

```python
with log.context.temporary(request_id="r-1"): ...
with log.tags.temporary("tag"): ...
with log.flags.temporary(verbose=True): ...
```

Семантика: значения меняются только внутри блока `with` (и действуют и в
дочерних потоках, если менеджер это поддерживает), после выхода откатываются.
У `ContextManager.temporary` и `FlagsManager.temporary` есть режим
`replace=True` — внутри блока остаётся только новый набор.

## Реальные примеры

- `managers/handlers.py` — `HandlersManager(CollectionMixin[Handler])`
- `managers/filters.py` — `FiltersManager(CollectionMixin[Filter])`
- `managers/processors.py` — `ProcessorsManager(CollectionMixin[Processor])`
- `managers/tags.py` — `TagsManager(CollectionMixin[str])` (переопределяет `get` → `set[str]`)
- `managers/level.py` — `LevelManager(ItemMixin[LevelType])`
- `managers/formatter.py` — `FormatterManager(ItemMixin[Formatter])`

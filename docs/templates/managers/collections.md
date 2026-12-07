# Шаблон: менеджеры-коллекции

Коллекционные менеджеры построены на `CollectionMixin` и управляют наборами
объектов: обработчики, фильтры, процессоры, теги.

## Общий API

| Метод                           | Описание                           |
| ------------------------------- | ---------------------------------- |
| `add(*items)`                   | добавить элементы                  |
| `get()`                         | кортеж (или `set` у `TagsManager`) |
| `remove(item)`                  | удалить; `True`, если элемент был  |
| `clear()`                       | удалить всё                        |
| `copy()`                        | независимая копия менеджера        |
| `len(m)`, `bool(m)`             | количество / «не пустой»           |
| `iter`, `in`, `[i]`, `reversed` | стандартные протоколы              |
| `temporary(...)`                | временный набор внутри `with`      |

## Доступ у логгера

```python
log.handlers.add(...) / .get() / .remove(h) / .clear()
log.filters.add(...) / .get() / .remove(f) / .clear()
log.processors.add(...) / .get() / .remove(p) / .clear()
log.tags.add("t1", "t2") / .get() / .remove("t1") / .clear()
```

## Временный набор

```python
with log.tags.temporary("migration", "step-1"):
    log.info("шаг")        # теги = исходные + migration + step-1

with log.handlers.temporary(tmp_handler):
    log.info("временный обработчик")
```

## Копирование

`copy()` возвращает менеджер с тем же содержимым, но независимым состоянием —
так устроены `log.clone()` и `container.clone()`:

```python
copied = log.handlers.copy()
```

## Глобальные менеджеры контейнера

У контейнера есть `container.globals` (`GlobalManager`) с теми же коллекциями:
процессоры, фильтры, обработчики. Они применяются к записям всех логгеров
контейнера (в дополнение к собственным).

```python
from turboprint_logger.managers import GlobalManager

container.globals.processors.add(MyProcessor())
container.globals.filters.add(MyFilter())
```

## Свой менеджер-коллекция

```python
from turboprint_logger.managers._mixins import CollectionMixin

class HooksManager(CollectionMixin[Callable]):
    ...
```

`__slots__`, блокировка и потокобезопасность уже внутри миксина.

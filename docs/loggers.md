# Логгеры

```python
from turboprint_logger import Config, Level, get_logger

log = get_logger("app", Config(level=Level.DEBUG))
assert get_logger("app") is log
```

Один логгер на имя в пределах [контейнера](containers.md). `Config` действует только
при первом создании; потом используйте `configure`. Напрямую `Logger()` не
создаётся.

## Имена

Имя приводится к нижнему регистру. Допустимы латинские буквы, цифры и `_ . -`;
разделители не могут стоять по краям или подряд. `__main__` — недопустимое имя
(`InvalidLoggerNameError`). Без имени возвращается `root`.

## Иерархия

Точка задаёт вложенность: `shop.api` → `shop` → `root`. Отсутствующие родители
создаются автоматически.

```python
parent = get_logger("shop")
parent.level.set(Level.ERROR)
child = get_logger("shop.api")

assert child.parent is parent
assert child.level.get() == Level.ERROR
```

Уровень копируется у родителя **один раз, при создании**.

> **Ловушка.** Если родителей ещё нет, `Config`, переданный дочернему логгеру,
> применяется и к ним, включая `root`. Сначала создайте родителей:
> `get_logger("root")`, затем `get_logger("shop")`.

## Что наследуется (propagation)

| Компонент    | Откуда берётся                                   |
| ------------ | ------------------------------------------------ |
| Процессоры   | свои и всех родителей                            |
| Фильтры      | свои и всех родителей                            |
| Обработчики  | только свои                                      |

Каждый новый логгер получает обработчики из значений по умолчанию контейнера.

```python
child.propagate = False     # не брать процессоры и фильтры родителей
```

## Порядок обработки записи

1. Проверка статуса и уровня логгера.
2. Создание `Record`: контекст, теги и флаги логгера плюс переданные в вызов.
3. `start` процессоров: глобальные, затем свои и родительские.
4. Глобальные фильтры.
5. Фильтры логгера и родителей.
6. Увеличение метрик.
7. Глобальные обработчики, затем обработчики логгера.
8. `end` процессоров в обратном порядке.

Если фильтр отбросил запись, шаги 6–8 не выполняются, в том числе `end`.

## Менеджеры

| Атрибут      | Что хранит | Основные методы                                   |
| ------------ | ---------- | ------------------------------------------------- |
| `level`      | порог      | `get`, `set`, `passed_level`, `temporary`         |
| `formatter`  | форматтер  | `get`, `set`, `temporary`                         |
| `handlers`   | список     | `add`, `get`, `remove`, `clear`, `temporary`      |
| `filters`    | список     | то же                                             |
| `processors` | список     | то же                                             |
| `tags`       | теги       | то же, `get()` возвращает `set`                   |
| `context`    | словарь    | см. [контекст](context.md)                        |
| `flags`      | словарь    | см. [флаги](context.md#флаги)                     |
| `status`     | выключатели| см. ниже                                          |
| `metrics`    | счётчики   | см. ниже                                          |

Свойства только для чтения: `name`, `logger_id`, `parent`, `container`.

```python
from turboprint_logger.handlers import NullHandler

with log.handlers.temporary(NullHandler()):           # replace=True по умолчанию
    log.info("никуда не выведется")
```

> `temporary` у уровня, форматтера, коллекций и статусов меняет значение для всех
> потоков и держит блокировку до выхода из блока.

## Настройка и клонирование

```python
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import StreamHandler

log.configure(Config(formatter=PlainFormatter(), handlers=[StreamHandler()]))
copy = log.clone("app.copy")
```

`configure` меняет только заданные поля; заменённые обработчики закрываются.

`clone` использует **те же объекты** обработчиков, фильтров и процессоров, поэтому
`shutdown()` одного логгера закроет обработчики и у другого. Имя по умолчанию —
`<имя>.clone`, то есть клон становится дочерним логгером.

### Поля `Config`

`level`, `formatter`, `processors`, `handlers`, `filters`, `propagate`, `status`,
`context`, `tags`, `flags`. Все необязательны. `level` принимает объект уровня, имя
или число.

## Статус

Компоненты: `logger`, `handlers`, `filters`, `global_handlers`, `global_filters`.
У каждого есть `enable()`, `disable()`, `toggle()`, `set()`, `enabled`,
`temporary(status=...)`.

```python
log.status.handlers.disable()      # запись обрабатывается, но своими не выводится
log.status.handlers.enable()

with log.status.logger.temporary(status=False):
    log.info("отброшено")
```

Выключенный `filters` или `global_filters` означает, что эти фильтры не
проверяются.

## Метрики

```python
log.metrics.items()              # {LevelType: количество}
log.metrics.get()                # {число уровня: количество}
log.metrics.total()
log.metrics.reset(Level.ERROR)   # reset() без аргумента сбрасывает всё
```

Считаются записи, прошедшие фильтры. Есть также `add(level)` и `subtract(level)`.

## Завершение

`flush()` сбрасывает буферы обработчиков. `shutdown()` делает то же, закрывает их,
выключает логгер и обнуляет метрики. Объект остаётся в контейнере выключенным.

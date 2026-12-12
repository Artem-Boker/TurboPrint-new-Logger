# Логгеры

```python
from turboprint_logger import Config, Level, get_logger

log = get_logger("app", Config(level=Level.DEBUG))
assert get_logger("app") is log
```

Один логгер на имя в пределах контейнера. `Config` учитывается только при первом
создании. Имя приводится к нижнему регистру; допустимы латиница, цифры, `_ . -`,
без разделителей по краям и подряд. Без имени возвращается `root`.

## Иерархия

```python
parent = get_logger("shop")
parent.level.set(Level.ERROR)
child = get_logger("shop.api")

assert child.parent is parent
assert child.level.get() == Level.ERROR
```

Уровень копируется от родителя **в момент создания**; позже изменения родителя
не переносятся.

### Что даёт propagation

По цепочке `логгер → родитель → root` собираются **только процессоры**. Фильтры и
обработчики применяются лишь собственные. Каждый новый логгер получает свой набор
обработчиков из значений по умолчанию контейнера.

```python
child.propagate = False   # не брать процессоры родителей
```

## Порядок обработки записи

1. Проверка статуса и уровня логгера.
2. Создание `Record` (контекст, теги, флаги).
3. `start` процессоров: глобальные, затем логгер и его родители.
4. Глобальные фильтры, затем фильтры логгера.
5. Увеличение метрик.
6. Глобальные обработчики, затем обработчики логгера.
7. `end` процессоров в обратном порядке (и для отброшенной записи тоже).

## Настройка и клонирование

```python
from turboprint_logger.formatters import PlainFormatter
from turboprint_logger.handlers import StreamHandler

log.configure(Config(formatter=PlainFormatter(), handlers=[StreamHandler()]))
copy = log.clone("app.copy")
```

`configure` меняет только заданные поля; заменённые обработчики закрываются. Клон
использует те же объекты обработчиков, фильтров и процессоров: `shutdown()` одного
логгера закроет обработчики и для другого. Без имени клон называется `<имя>.clone`.

## Статус

Компоненты: `logger`, `handlers`, `filters`, `global_handlers`, `global_filters`.
У каждого есть `enable()`, `disable()`, `toggle()`, `set()`, `enabled`, `temporary()`.

```python
log.status.handlers.disable()
log.status.handlers.enable()
```

> Отключение `filters` или `global_filters` сейчас **отбрасывает все записи**.

## Метрики

```python
log.metrics.items()                # {LevelType: количество}
log.metrics.total()
log.metrics.reset(Level.ERROR)     # или reset() — всё
```

Есть также `get()` (ключи — числа), `add(level)`, `subtract(level)`.

## Завершение

`flush()` сбрасывает буферы. `shutdown()` закрывает обработчики, выключает логгер
и обнуляет метрики; объект остаётся в контейнере выключенным.

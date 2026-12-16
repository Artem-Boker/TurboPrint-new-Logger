# Контейнеры

Контейнер — отдельное дерево логгеров со своим `root`, значениями по умолчанию и
глобальными компонентами. Удобен, чтобы настройки библиотеки или подсистемы не
задевали остальное приложение.

```python
from turboprint_logger import Config, Container, Level
from turboprint_logger.handlers import StreamHandler

box = Container.get_container("service")   # или turboprint_logger.get_container
box.defaults.handlers.add(StreamHandler())
box.defaults.level.set(Level.DEBUG)

log = box.get_logger("api")
log.debug("готов")
```

Один контейнер на имя; имя приводится к нижнему регистру, `logging`
зарезервировано.

> **У нового контейнера нет обработчиков.** Без `defaults.handlers` или
> `Config(handlers=...)` он ничего не выводит. Порог по умолчанию — `NOTSET`.

`get_default_container()` возвращает контейнер `default`: цветной `StreamHandler`,
порог `INFO`.

## Значения по умолчанию

`box.defaults` — это `level`, `formatter`, `handlers`, `filters`, `processors`,
`context`, `tags`. Они применяются при создании логгера к полям, не заданным в его
`Config`. Уровень дочернего логгера без явного `level` берётся у родителя.
`flags` и `status` из `defaults` не применяются.

Изменение `defaults` не затрагивает уже созданные логгеры.

## Конфиги по префиксу

```python
box.set_default_config_for("db", Config(level=Level.WARNING))
assert box.get_logger("db.pool").level.get() == Level.WARNING
```

Действует самый длинный совпавший префикс. Явный `config` в `get_logger` заменяет
префиксный целиком, без объединения. Как и любой `Config`, префиксный достаётся и
ещё не созданным родителям — см. [известные проблемы](known-issues.md).

## Глобальные компоненты

```python
from turboprint_logger.processors import SecurityProcessor

box.globals.processors.add(SecurityProcessor())
```

В обработке участвуют:

- `globals.processors`, `globals.filters`, `globals.handlers` — для всех логгеров;
- `globals.status.filters` и `.handlers` — выключают **локальные** фильтры и
  обработчики всех логгеров;
- `globals.status.global_filters` и `.global_handlers` — выключают глобальные;
- `globals.propagate = False` — не брать процессоры родителей.

## Операции

```python
box.configure(Config(level=Level.DEBUG))   # применить ко всем логгерам
box.get_metrics()                          # {имя: {LevelType: количество}}
copy = box.clone("service_copy")           # настройки без логгеров
log = box.get_logger("api")
box.unregister_logger(log)
box.register_logger(log)
box.flush()
box.shutdown()                             # закрыть всё и забыть логгеры
```

`clone` использует те же объекты обработчиков. `shutdown` закрывает также
обработчики из `defaults` и `globals`.

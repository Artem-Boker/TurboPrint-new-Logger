# Контейнеры

Контейнер — отдельный реестр логгеров со своими значениями по умолчанию.

```python
from turboprint_logger import Config, Container, Level
from turboprint_logger.handlers import StreamHandler

box = Container.get_container("service")
box.defaults.handlers.add(StreamHandler())

log = box.get_logger("api")
```

Один контейнер на имя. Имя `logging` зарезервировано. Напрямую `Container()` не
создаётся.

> **У нового контейнера нет обработчиков.** Без `defaults.handlers` или
> `Config(handlers=...)` он ничего не выводит.

> **Изоляция неполная.** Родитель (`root` и промежуточные имена) сейчас берётся из
> контейнера `default`. Из-за этого уровень и процессоры приходят оттуда, а
> `box.defaults.level` перекрывается. Задавайте уровень явно: `log.level.set(...)`
> или `Config(level=...)`.

## Значения по умолчанию

`box.defaults` содержит `level`, `formatter`, `handlers`, `filters`, `processors`,
`context`, `tags`. Применяются при создании логгера к тем полям, которых нет в его
`Config`. Флаги и статусы из `defaults` не применяются.

## Префиксные конфиги

```python
box.set_default_config_for("db", Config(level=Level.DEBUG))
assert box.get_logger("db.pool").level.get() == Level.DEBUG
```

Действует самый длинный совпавший префикс. Явный `config` в `get_logger` полностью
заменяет префиксный, они не объединяются.

## Глобальные компоненты

```python
from turboprint_logger.processors import SecurityProcessor

box.globals.processors.add(SecurityProcessor())
```

Из `globals` в обработке участвуют `processors`, `filters`, `handlers` и статусы
`global_filters`, `global_handlers`. Остальные поля не используются.

## Прочее

```python
box.configure(Config(level=Level.DEBUG))   # все существующие логгеры
box.get_metrics()                          # {имя: {уровень: количество}}
box.clone("service_copy")                  # настройки без логгеров
box.register_logger(log)
box.unregister_logger(log)
box.flush()
box.shutdown()
```

`get_default_container()` — контейнер `default`: цветной `StreamHandler`, уровень
`INFO`.

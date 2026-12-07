# Контейнеры

Контейнер хранит логгеры и значения по умолчанию для новых логгеров. Логгеры
из разных контейнеров изолированы друг от друга.

## Получение контейнера

```python
from turboprint_logger import Container

container = Container.get_container("service")
```

`Container` — синглтон по имени: повторный вызов с тем же именем вернёт тот же
контейнер. Напрямую конструктор вызывать нельзя — используйте
`Container.get_container()`. Имя по умолчанию — `"default"`.

## Клонирование

```python
copy = container.clone("копия")   # копия со всеми настройками
```

## Значения по умолчанию

```python
from turboprint_logger import Config, Level
from turboprint_logger.handlers import StreamHandler

container.defaults.level.set(Level.INFO)
container.defaults.handlers.add(StreamHandler())
```

Эти настройки применяются ко **всем новым логгерам** контейнера (кроме тех, для
которых есть префиксные конфиги или передан явный `Config`).

## Префиксные конфигурации

Настройки для всех логгеров с определённым префиксом имени:

```python
container.set_default_config_for("service.db", Config(level=Level.DEBUG))

log = container.get_logger("service.db.pool")   # получит уровень DEBUG
```

Приоритет разрешения конфигурации для логгера:

1. явный `config` в `get_logger(name, config)`;
2. префиксные конфиги `set_default_config_for` (наиболее длинный совпавший префикс);
3. значения по умолчанию (`defaults`).

## Логгеры контейнера

```python
container.get_logger("app")           # получить/создать логгер в этом контейнере
container.register_logger(log)        # зарегистрировать существующий
container.unregister_logger(log)      # убрать из контейнера
```

Глобальные компоненты (`container.globals`) — процессоры, фильтры, обработчики —
применяются к записям **всех** логгеров контейнера.

## Метрики

```python
container.get_metrics()
# {"app": {LevelType.INFO: 5, ...}, "app.db": {...}}
```

## Конфигурация всего контейнера

```python
container.configure(Config(level=Level.DEBUG))
```

## Завершение работы

```python
container.flush()      # сбросить буферы всех обработчиков
container.shutdown()   # сбросить и закрыть всё
```

## Контейнер по умолчанию

`get_default_container()` — контейнер `"default"`, который использует
`StreamHandler` с цветным `SimpleFormatter` и уровень `INFO`. Его настройки
меняются так же, как и у любого другого контейнера.

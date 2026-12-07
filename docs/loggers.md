# Логгеры

## Получение логгера

```python
from turboprint_logger import get_logger

log = get_logger("app")
```

`get_logger` — синоним `Logger.get_logger(name)`. Логгер — синглтон по имени:
повторный вызов с тем же именем вернёт тот же объект. Напрямую конструктор
вызывать нельзя (`Logger` — singleton, используйте `Logger.get_logger()`).

Создание с конфигурацией:

```python
from turboprint_logger import Config, Level, get_logger

log = get_logger("app", Config(level=Level.DEBUG))
```

## Иерархия логгеров

```python
parent = get_logger("shop")
child = get_logger("shop.api")

child.parent is parent   # True
```

Имя без точек наследуется от `root`. Если у дочернего логгера не задан уровень,
он берётся от родителя на момент создания.

### Propagation

По умолчанию запись проходит через цепочку `child → parent → root`: процессоры,
фильтры и обработчики каждого логгера в цепочке применяются к записи. Отключить:

```python
log.propagate = False   # логгер обрабатывает записи сам, без родителей
log.propagate           # прочитать
```

## Клонирование

```python
copy = log.clone("новое.имя")   # копия настроек под новым именем
auto  = log.clone()             # имя по умолчанию: "<имя>.clone"
```

## Конфигурация после создания

```python
from turboprint_logger import Config, Level
from turboprint_logger.formatters import JSONFormatter
from turboprint_logger.handlers import RotatingFileHandler

log.configure(
    Config(
        level=Level.INFO,
        formatter=JSONFormatter(exclude=["frame"]),
        handlers=[RotatingFileHandler("logs/app.log", max_bytes=1_000_000, backup_count=3)],
    )
)
```

Старые обработчики при `configure` закрываются и заменяются новыми.

## Метрики

`MetricsManager` считает количество записей по уровням:

```python
log.metrics.items()    # {LevelType.INFO: 3, LevelType.ERROR: 1, ...}
log.metrics.total()    # всего записей
log.metrics.get()      # {значение_уровня: количество}
log.metrics.add(level)        # вручную увеличить счётчик
log.metrics.subtract(level)   # уменьшить (False, если счётчик пуст)
log.metrics.reset()           # обнулить всё
log.metrics.reset(Level.ERROR)  # обнулить один уровень
```

Метрики также доступны на уровне контейнера — `container.get_metrics()` вернёт
словарь `{имя_логгера: {уровень: количество}}`.

## Состояние логгера

```python
log.status.logger.enable() / .disable() / .toggle()
log.status.logger.enabled          # True/False
log.status.handlers.disable()      # отключить обработчики логгера
log.status.filters.disable()       # отключить фильтры логгера
```

Подробности — [Шаблоны: managers → status](templates/managers/status.md).

## Завершение работы

```python
log.flush()       # сбросить буферы обработчиков
log.shutdown()    # сбросить, закрыть обработчики, отключить логгер
```

s# Шаблон: StatusManager

`managers/status.py` — переключатели «включённости» логгера и его компонентов.

## Структура

`StatusManager` содержит пять компонентов `StatusComponent`:

| Компонент         | Что включает/выключает            |
| ----------------- | --------------------------------- |
| `logger`          | логгер целиком                    |
| `handlers`        | обработчики логгера               |
| `filters`         | фильтры логгера                   |
| `global_handlers` | глобальные обработчики контейнера |
| `global_filters`  | глобальные фильтры контейнера     |

По умолчанию все включены (`status=True`).

## API компонента

```python
comp = StatusComponent(status=True)

comp.enabled            # свойство: True/False
comp.get() / .set(True)
comp.enable() / .disable()
comp.toggle()           # переключить, вернуть новое значение
comp.copy()
bool(comp)
```

## Использование у логгера

```python
log.status.logger.disable()        # логгер молчит
log.status.logger.enable()
log.status.logger.toggle()

log.status.handlers.disable()      # собственные обработчики не выводят
log.status.filters.disable()       # фильтры логгера не применяются
log.status.global_handlers.disable()
log.status.global_filters.disable()
```

## Временное состояние

Все компоненты — `TemporaryMixin`, поэтому доступен `temporary`:

```python
with log.status.logger.temporary(status=False):
    log.info("не выведется")
```

`temporary` у `StatusComponent` принимает только именованный аргумент
`status=...`; другие ключи вызывают ошибку.

## Копирование

`StatusManager.copy()` и `copy.copy(manager)` возвращают копию со значениями
всех пяти компонентов — используется в `log.clone()` и `container.clone()`.

## Строка и repr

`str(log.status)` / `repr(log.status)` показывают текущие значения всех
компонентов — удобно при отладке.

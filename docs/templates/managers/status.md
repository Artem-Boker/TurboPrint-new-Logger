# Статусы

`log.status`: `logger`, `handlers`, `filters`, `global_handlers`, `global_filters`.

```python
component = log.status.logger
component.disable()
component.enable()
component.toggle()
component.set(True)

with component.temporary(status=False):
    log.info("не выведется")
```

Что означает выключение каждого компонента, см. [логгеры](../../loggers.md#статус).

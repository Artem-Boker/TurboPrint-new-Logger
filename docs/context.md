# Контекст, теги и флаги

```python
log.info("запрос", context={"path": "/api"}, tags=["http"], flags={"slow": False})
```

Значения записи добавляются к значениям логгера и имеют приоритет.

## Контекст

```python
log.context.update(service="api")
log.context["service"] = "web"
log.context.get()
del log.context["service"]
log.context.clear()

with log.context.temporary(request_id="r-42"):
    log.info("внутри есть request_id")
```

`replace=True` оставляет внутри блока только переданные ключи. Ключи: латиница,
цифры, `_`, `-`; приводятся к нижнему регистру.

## Флаги

```python
log.flags.update(verbose=True)
log.flags["verbose"] = False
log.flags.is_enabled("other", default=True)
del log.flags["verbose"]

with log.flags.temporary(trace=True):
    log.info("детально")
```

## Теги

```python
log.tags.add("backend", "db")
log.tags.remove("db")
"backend" in log.tags

with log.tags.temporary("migration", replace=False):
    log.info("backend + migration")
```

У тегов `temporary` по умолчанию **заменяет** набор (`replace=True`).

## Потоки и asyncio

`context` и `flags` хранятся в `contextvars`. Значения, заданные через `update`
после создания, **не видны в новых потоках**. Задачи asyncio получают копию
контекста при создании. Теги общие для всех потоков, но `tags.temporary` блокирует
остальные потоки до выхода из блока.

## Объекты с `__log__`

```python
class User:
    def __log__(self):
        return {"id": 1, "name": "bob"}


log.info("вход", context={"user": User()})
# context: {"user.id": 1, "user.name": "bob"}
```

Работает только для `context` самой записи. Если `__log__` выбросил исключение или
вернул не словарь, ключ пропускается.

## LocaleManager

Хранит язык (`ru_RU` или `en_US`, по умолчанию `en_US`) отдельно для каждого потока.
Библиотека пока это значение нигде не использует.

# Контекст, теги и флаги

Их можно задать логгеру (для всех записей) или одному вызову. Значения вызова
добавляются к значениям логгера и имеют приоритет.

```python
log.info("запрос", context={"path": "/api"}, tags=["http"], flags={"slow": False})
```

## Контекст

```python
log.context.update(service="api")
log.context["service"] = "web"
log.context.get()               # копия словаря
log.context.keys()
del log.context["service"]
log.context.clear()

with log.context.temporary(request_id="r-42"):
    log.info("внутри есть request_id")
```

`temporary(replace=True, ...)` оставляет в блоке только переданные ключи.

Ключи, заданные через `log.context`, проверяются (латиница, цифры, `_`, `-`) и
приводятся к нижнему регистру. Ключи `context` одного вызова не проверяются.

## Флаги

```python
log.flags.update(verbose=True)
log.flags["verbose"] = False
log.flags.is_enabled("other", default=True)
del log.flags["verbose"]

with log.flags.temporary(trace=True):
    log.info("детально")
```

`clear()` возвращает флаги, заданные при создании менеджера. У записи есть
`enabled_flags` и `disabled_flags`.

## Теги

```python
log.tags.add("backend", "db")
log.tags.remove("db")
assert "backend" in log.tags

with log.tags.temporary("migration", replace=False):
    log.info("backend и migration")
```

В отличие от контекста и флагов, `temporary` у тегов по умолчанию **заменяет** набор.

## Потоки и asyncio

`context` и `flags` хранятся в `contextvars`:

- значения, заданные через `update`, **не видны в новых потоках** — задавайте их
  внутри самого потока. Для `context` это касается и значений из `Config` или
  файла конфигурации;
- задача asyncio получает копию значений на момент создания.

Теги общие для всех потоков, а `tags.temporary` блокирует остальные потоки до
выхода из блока.

## Объекты с `__log__`

```python
class User:
    def __log__(self):
        return {"id": 1, "name": "bob"}


log.info("вход", context={"user": User()})
# context: {"user.id": 1, "user.name": "bob"}
```

Работает только для `context` самого вызова. Если метод выбросил исключение или
вернул не словарь, ключ пропускается, а в `stderr` выводится ошибка.

## LocaleManager

Язык сообщений об ошибках библиотеки: `en` (по умолчанию) или `ru`. Значения вида
`ru_RU` тоже принимаются, неизвестный язык заменяется на `en`.

```python
from turboprint_logger import LocaleManager

LocaleManager.set("ru")
with LocaleManager.temporary("en"):
    log.info("внутри ошибки библиотеки будут на английском")
```

Значение хранится отдельно для каждого потока: в новом потоке (и в потоках таймеров
обработчиков) снова действует `en`. Сами записи лога не переводятся.

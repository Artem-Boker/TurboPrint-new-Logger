# Контекст, теги и флаги

Всё это — данные записи. Контекст и флаги — словари, теги — набор строк.
Задаются логгеру (действуют на все записи) или отдельной записи.

## Контекст

```python
log.context.update(service="api")     # добавить/обновить ключи
log.context.get()                     # {"service": "api"}
log.context.keys() / .values() / .items()
log.context["service"]                # чтение
log.context["service"] = "web"        # запись
del log.context["service"]            # удаление
log.context.clear()                   # очистить всё
```

Контекст логгера автоматически попадает в каждую запись и объединяется
с контекстом самой записи (запись имеет приоритет).

### Временный контекст

```python
with log.context.temporary(request_id="r-42"):
    log.info("Обработка запроса")     # request_id есть в записи
# после выхода значение откатилось
```

С аргументом `replace=True` внутри блока остаётся только новый контекст.

## Теги

```python
log.tags.add("backend", "db")     # добавить теги
log.tags.get()                    # {"backend", "db"}
log.tags.remove("db")             # удалить
log.tags.clear()
"backend" in log.tags             # проверка
```

### Временные теги

```python
with log.tags.temporary("migration"):
    log.info("шаг 1")
```

## Флаги

```python
log.flags.update(verbose=True)     # задать флаги
log.flags.get()                    # {"verbose": True}
log.flags["verbose"] = False       # запись
log.flags.is_enabled("verbose")    # True
log.flags.is_enabled("other", default=True)  # отсутствует → default
del log.flags["verbose"]
log.flags.clear()
```

### Временные флаги

```python
with log.flags.temporary(trace=True):
    log.info("детально")
```

## На уровне записи

Каждый метод логирования принимает `tags`, `flags`, `context` — они относятся
только к этой записи:

```python
log.info("запрос", context={"path": "/api"}, tags=["http"], flags={"slow": False})
```

## Локализация сообщений

`LocaleManager` — глобальный переключатель языка библиотечных сообщений:

```python
from turboprint_logger.managers import LocaleManager

LocaleManager.set("en_US")          # "ru_RU" (по умолчанию) или "en_US"
with LocaleManager.temporary("en_US"):
    ...
```

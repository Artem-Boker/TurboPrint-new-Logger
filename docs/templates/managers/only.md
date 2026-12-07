# Шаблон: менеджеры единичных значений

Менеджеры на `ItemMixin` и словарных миксинах хранят одно значение или
словарь. Все — с `default`, `set/get/copy` и `temporary`.

## LevelManager

Порог уровня логгера.

```python
log.level.set(Level.DEBUG)
log.level.get()                      # LevelType
log.level.passed_level(Level.INFO)   # True, если уровень проходит порог
```

Значение по умолчанию — `Level.NOTSET` (реальный порог задаёт контейнер, обычно
`INFO`). Класс: `managers/level.py`.

## FormatterManager

Форматтер логгера. По умолчанию — `SimpleFormatter()`. Класс:
`managers/formatter.py`.

```python
log.formatter.set(JSONFormatter(exclude=["frame"]))
log.formatter.get()
```

## ContextManager

Словарь контекста (`managers/context.py`). Хранится в `contextvars` — контекст
по умолчанию изолирован по потоку/задаче.

```python
log.context.update(service="api")
log.context["service"] = "web"       # как dict
del log.context["service"]
log.context.get() / .keys() / .values() / .items()
log.context.clear()

with log.context.temporary(request_id="r-1"): ...   # добавить ключи внутри блока
with log.context.temporary(replace=True, env="prod"): ...  # полностью заменить
```

## FlagsManager

Словарь `str → bool` (`managers/flags.py`).

```python
log.flags.update(verbose=True)
log.flags["verbose"] = False
log.flags.is_enabled("verbose")              # True
log.flags.is_enabled("other", default=True)  # нет ключа → default
del log.flags["verbose"]
log.flags.clear()
```

## LocaleManager

Глобальный язык сообщений библиотеки (`managers/locale.py`), поддерживаются
`"ru_RU"` и `"en_US"`. Класс-методы — применяется ко всей библиотеке:

```python
LocaleManager.set("en_US")
LocaleManager.get()
with LocaleManager.temporary("en_US"): ...
```

## Общий API

| Метод               | Уровень | Форматтер |  Контекст  |   Флаги    |
| ------------------- | :-----: | :-------: | :--------: | :--------: |
| `set(...)`          |    ✔    |     ✔     | — (update) | — (update) |
| `get()`             |    ✔    |     ✔     |     ✔      |     ✔      |
| `default`           |    ✔    |     ✔     |     —      |     —      |
| `copy()`            |    ✔    |     ✔     |     ✔      |     ✔      |
| `temporary(...)`    |    ✔    |     ✔     |     ✔      |     ✔      |
| `clear()`           |    —    | (remove)  |     ✔      |     ✔      |
| `items/keys/values` |    —    |     —     |     ✔      |     ✔      |

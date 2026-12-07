# Процессоры

Процессоры изменяют запись **до** фильтрации и форматирования.

## Добавление

```python
from turboprint_logger.processors import MessageContextProcessor, SecurityProcessor

log.processors.add(
    SecurityProcessor(),                 # маскирует чувствительные ключи в context
    MessageContextProcessor(env="prod"), # подставляет ${env} в сообщение
)

log.processors.get()                 # кортеж процессоров
log.processors.remove(processor)     # удалить (True, если был)
log.processors.clear()               # удалить все
```

## Встроенные процессоры

| Процессор                 | Назначение                                                                     |
| ------------------------- | ------------------------------------------------------------------------------ |
| `SecurityProcessor`       | маскирует значения по шаблонам имён ключей (`sensitive_patterns`, `mask_char`) |
| `MessageContextProcessor` | подстановка `${ключ}` из контекста в текст сообщения                           |
| `FieldsProcessor`         | переименование, удаление и добавление полей                                    |
| `CallbackProcessor`       | ваши функции `on_start` / `on_end`                                             |

## Примеры

```python
log.processors.add(SecurityProcessor())
log.info("login", context={"user": "bob", "password": "secret"})
# context: {'user': 'bob', 'password': '******'}
```

```python
log.processors.add(MessageContextProcessor(env="prod"))
log.info("Сервис ${env} запущен")
# сообщение: "Сервис prod запущен"
```

```python
from turboprint_logger.processors import FieldsProcessor

log.processors.add(
    FieldsProcessor(
        rename={"message": "msg"},
        remove=["frame"],
        add={"app": "my-service"},
    )
)
```

## CallbackProcessor

```python
from turboprint_logger.processors import CallbackProcessor

log.processors.add(
    CallbackProcessor(
        on_start=lambda record: ... ,  # до обработки записи
        on_end=lambda record: ...,     # после (даже если фильтр отбросил запись)
    )
)
```

## Порядок применения

Процессоры применяются в порядке цепочки логгеров и логгеров контейнера
(`child → parent → root` → глобальные). Если процессор вернул `None`,
запись отбрасывается. Если во время обработки возникло исключение, запись
пропускается, а вызываются методы `end` уже применённых процессоров.

## Глобальные процессоры

Процессоры контейнера (`container.globals.processors`) применяются к записям
всех логгеров контейнера — см. [Контейнеры](containers.md).

## Свой процессор

Создаётся наследованием `Processor` — методы `start(record) -> Record | None`
и `end(record)`. См. [Шаблоны: interfaces → processors](templates/interfaces/processors.md).

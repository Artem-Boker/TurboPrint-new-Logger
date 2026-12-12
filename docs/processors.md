# Процессоры

`start(record)` вызывается до фильтров, `end(record)` — после обработчиков.

```python
from turboprint_logger.processors import MessageContextProcessor, SecurityProcessor

log.processors.add(SecurityProcessor(), MessageContextProcessor(env="prod"))
log.info("Сервис ${env}", context={"password": "secret"})
# message: "Сервис prod", context: {"password": "******"}
```

| Процессор                 | Назначение                                              |
| ------------------------- | ------------------------------------------------------- |
| `SecurityProcessor`       | маскирует значения по именам ключей                     |
| `MessageContextProcessor` | подставляет `${ключ}` в сообщение                       |
| `FieldsProcessor`         | `rename`, `remove`, `add`, `key_ignore_case`            |
| `CallbackProcessor`       | `on_start`, `on_end`                                    |
| `TimestampProcessor`      | **не работает**, см. [проблемы](known-issues.md)        |

## SecurityProcessor

Маскирует **только `context`** (включая вложенные словари и списки). Текст сообщения
не изменяется: `log.info(f"password={pw}")` утечёт в лог.

Шаблоны по умолчанию: `api_key$`, `api_secret$`, `access_token$`, `refresh_token$`,
`client_secret$`, `client_id$`, `password$`, `secret$`, `token$`.
`sensitive_patterns` **заменяет** этот список; шаблоны приводятся к нижнему регистру.
Длина маски равна длине значения.

## FieldsProcessor

Работает с ключами `context`, а не с полями `Record`.

```python
from turboprint_logger.processors import FieldsProcessor

log.processors.add(
    FieldsProcessor(rename={"uid": "user_id"}, remove=["debug"], add={"app": "api"})
)
```

## Особенности

- Возврат `None` из `start` **не отбрасывает** запись; для этого нужен фильтр.
- Исключение в `start` выводится в `stderr`, обработка продолжается.
- Изменять можно только `message`, `level`, `context`, `tags`, `flags`,
  `exception_info`.

# Процессоры

Процессор изменяет запись: `start(record)` вызывается до фильтров, `end(record)` —
после обработчиков.

```python
from turboprint_logger.processors import MessageContextProcessor, SecurityProcessor

log.processors.add(SecurityProcessor(), MessageContextProcessor(env="prod"))
log.info("Сервис ${env}", context={"password": "secret"})
# message: "Сервис prod", context: {"password": "******"}
```

| Процессор                 | Параметры                                  |
| ------------------------- | ------------------------------------------ |
| `SecurityProcessor`       | `sensitive_patterns`, `mask_char="*"`      |
| `MessageContextProcessor` | `**context` — подстановки `${ключ}`        |
| `FieldsProcessor`         | `rename`, `remove`, `add`, `key_ignore_case` |
| `TimestampProcessor`      | `field="timestamp"`, `format`              |
| `CallbackProcessor`       | `on_start`, `on_end`                       |

Порядок важен: ставьте `SecurityProcessor` **до** `MessageContextProcessor`, иначе
секрет из контекста попадёт в сообщение.

## SecurityProcessor

Маскирует значения по именам ключей `context`, включая вложенные словари и списки.

> Текст сообщения **не маскируется**: `log.info(f"password={pw}")` запишет пароль.

Шаблоны по умолчанию: `api_key$`, `api_secret$`, `access_token$`,
`refresh_token$`, `client_secret$`, `client_id$`, `password$`, `secret$`, `token$`.
`sensitive_patterns` **заменяет** этот список. Регистр не учитывается. Длина маски
равна длине значения.

## MessageContextProcessor

Берёт значения из контекста записи и из своих аргументов; аргументы имеют
приоритет. Неизвестные `${...}` остаются как есть.

## FieldsProcessor

Работает с ключами `context`, а не с полями `Record`. Порядок: переименование,
удаление, добавление. `key_ignore_case=True` переводит все ключи в нижний регистр.

```python
from turboprint_logger.processors import FieldsProcessor

log.processors.add(
    FieldsProcessor(rename={"uid": "user_id"}, remove=["debug"], add={"app": "api"})
)
```

## TimestampProcessor

Добавляет время записи в `context`. `format`: `"iso"`, `"epoch"` или функция
`datetime -> значение`.

```python
from turboprint_logger.processors import TimestampProcessor

log.processors.add(TimestampProcessor("ts", format="epoch"))
```

## Правила

- `start` обязан вернуть `Record`. Возврат `None` сейчас приводит к
  `AttributeError` в вызове логирования; чтобы отбросить запись, используйте фильтр.
- Исключение в `start` или `end` выводится в `stderr`, обработка продолжается.
- `end` не вызывается для записи, отброшенной фильтром.
- Изменять можно только поля из [таблицы Record](record.md).

Свой процессор — по [шаблону](templates/interfaces/processors.md).

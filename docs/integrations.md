# Интеграции

## Стандартный `logging`

```python
import logging
from turboprint_logger import install_adapter

install_adapter()   # перенаправляет записи корневого logging-логгера в turboprint
logging.getLogger("lib").warning("из stdlib")
```

Записи попадают в turboprint-логгер с тем же именем. Исключения (`exc_info`)
передаются как информация об исключении, а `extra` и прочие поля записи — в
`context`. Повторный вызов с тем же уровнем возвращает уже установленный адаптер.

## Адаптация своих объектов: `__log__`

Если объект контекста имеет метод `__log__()`, возвращающий словарь, он
автоматически «распаковывается» в контекст записи:

```python
class User:
    def __log__(self):
        return {"user_id": self.id, "user_name": self.name}

log.info("вход", context={"who": User()})
# context: {'user_id': 1, 'user_name': 'bob'}
```

Если `__log__()` выбрасывает исключение, значение берётся как есть. В ROADMAP
заявлены готовые адаптеры для `dataclass`, Pydantic и attrs.

## Плагины

Пакет поддерживает регистрацию плагинов (entry points) в `core/plugins` —
сторонние пакеты могут добавлять свои обработчики, форматтеры, фильтры и
процессоры.

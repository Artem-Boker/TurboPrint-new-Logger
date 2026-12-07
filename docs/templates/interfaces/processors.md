# Шаблон: Processor

Базовый класс — `turboprint_logger.interfaces.Processor`.

## Интерфейс

```python
from turboprint_logger.interfaces import Processor
from turboprint_logger.core.record import Record


class Processor(ABC):  # оба метода не абстрактные
    def start(self, record: Record) -> Record | None:
        """Изменить запись перед фильтрами/обработчиками.
        None — отбросить запись."""

    def end(self, record: Record) -> None:
        """Вызывается после обработки записи (даже если её отбросили)."""
```

## Шаблон

```python
from turboprint_logger.interfaces import Processor


class UppercaseProcessor(Processor):
    def start(self, record):
        record.message = record.message.upper()
        return record       # вернуть изменённую запись
```

## Использование

```python
log.processors.add(UppercaseProcessor())
```

## Порядок и ошибки

- Процессоры применяются по цепочке логгеров (`child → parent → root`) и
  глобальных процессоров контейнера.
- Если `start` вернул `None`, запись отбрасывается — дальнейшие процессоры и
  обработчики её не увидят.
- Если в `start` возникло исключение, запись пропускается, а для **уже
  применённых** процессоров вызывается `end` (в обратном порядке). Поместите
  очистку ресурсов в `end`, а не в `start`.

## Рекомендации

- Мутируйте копию словарей (`record.context.copy()`), а не саму запись на месте,
  если процессор может добавить ключи.
- Смотрите `SecurityProcessor` (маскирование по шаблонам ключей) и
  `FieldsProcessor` (rename/remove/add) как образец.
- Процессоры делятся на внутренние и внешние (с версии 0.3.1) — внутренние
  работают до фильтров, внешние после.

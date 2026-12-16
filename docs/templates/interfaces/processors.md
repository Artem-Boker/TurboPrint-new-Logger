# Шаблон: Processor

```python
from turboprint_logger.interfaces import Processor


class UpperProcessor(Processor):
    def start(self, record):
        record.message = record.message.upper()
        return record

    def end(self, record) -> None:
        pass


log.processors.add(UpperProcessor())
```

Оба метода необязательны. Менять запись можно только в `start`; `end` получает её
только для чтения.

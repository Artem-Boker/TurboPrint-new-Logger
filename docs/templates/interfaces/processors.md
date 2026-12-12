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

Оба метода необязательны. `end` вызывается после обработки, в обратном порядке, и
получает запись только для чтения. Пишите в `context` новый словарь или изменяйте
`record.context` в `start`.

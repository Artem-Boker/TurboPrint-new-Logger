# TurboPrint-logger

Библиотека логирования для Python: 19 уровней с цветом и эмодзи, иерархия логгеров,
изолированные контейнеры, фильтры, процессоры, ротация файлов и конфигурация из
JSON/YAML.

- Версия **0.4.1**, Python **3.14+**, лицензия MIT
- Зависимости: `colorama`, `emoji`, `markupsafe`
- Репозиторий: <https://github.com/Artem-Boker/TurboPrint-logger>

## Установка

```bash
pip install TurboPrint-logger
pip install "TurboPrint-logger[cli]"   # CLI: rich + typer
```

## Быстрый старт

```python
from turboprint_logger import Level, get_logger

log = get_logger("app")
log.level.set(Level.DEBUG)          # по умолчанию INFO

log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.log(Level.SUCCESS, "Миграция завершена")
```

## Возможности

| Область      | Что есть                                                        |
| ------------ | --------------------------------------------------------------- |
| Уровни       | 19 стандартных и регистрация своих                              |
| Обработчики  | поток, буфер, файл, ротация по размеру и времени, маршрутизация |
| Форматтеры   | шаблон, JSON, YAML, HTML, regex, только сообщение, своя функция |
| Фильтры      | 15 готовых и отрицание через `~`                                |
| Процессоры   | маскирование, подстановки, поля, временная метка, свои функции  |
| Декораторы   | `timed`, `retry`, `event`, `deprecated` (sync и async)          |
| Данные       | контекст, теги, флаги                                           |

> Перед использованием в рабочем проекте прочитайте
> [известные проблемы](docs/known-issues.md): среди них есть влияющие на уровни
> логгеров и на сохранность файлов.

## Документация

Начните с [быстрого старта](docs/quickstart.md). Полное оглавление —
[docs/index.md](docs/index.md). История версий — [CHANGELOG](CHANGELOG.md).

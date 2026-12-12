# TurboPrint-logger

Библиотека логирования для Python: цветной вывод, эмодзи уровней, иерархия логгеров,
фильтры, процессоры, ротация файлов, конфигурация из JSON/YAML.

- Python **3.14+**, лицензия MIT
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
log.level.set(Level.DEBUG)   # по умолчанию INFO

log.info("Сервер запущен", context={"port": 8000}, tags=["startup"])
log.warning("Диск почти заполнен")
```

## Что внутри

- 18 уровней и регистрация собственных
- 8 обработчиков, 7 форматтеров, 15 фильтров, 5 процессоров
- контекст, теги и флаги
- декораторы `timed`, `retry`, `event`, `deprecated` (sync и async)
- контейнеры логгеров, конфигурация из файла, CLI

Часть возможностей сейчас работает не так, как можно ожидать. Перед использованием
прочитайте [известные проблемы](docs/known-issues.md).

## Документация

[docs/index.md](docs/index.md) · [быстрый старт](docs/quickstart.md) ·
[разработка](docs/development.md) · [CHANGELOG](CHANGELOG.md)

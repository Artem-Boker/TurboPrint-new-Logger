# CLI

CLI — необязательная зависимость (extra `cli`: `rich`, `typer`). Без неё импорт
CLI поднимает `LibraryImportError`.

```bash
pip install "TurboPrint-logger[cli]"
```

## Запуск

Две команды — полное имя и короткий алиас:

```bash
turboprint ...
tp ...
```

## Команды

### `version`

```bash
turboprint version
# TurboPrint-Logger version: 0.4.1
```

### `levels`

Таблица всех зарегистрированных уровней с эмодзи, цветом и значением:

```bash
turboprint levels
turboprint levels --columns 2
```

| Опция       | По умолчанию | Описание            |
| ----------- | ------------ | ------------------- |
| `--columns` | `3`          | количество столбцов |

Вывод делается через [rich](https://rich.readthedocs.io/): эмодзи, ANSI-цвета
уровней, выравнивание по столбцам.

## Справка

```bash
turboprint --help
turboprint levels --help
```

CLI построен на [typer](https://typer.tiangolo.com/) в режиме `rich_markup_mode="rich"`,
поэтому справка тоже цветная.

## Планы

В ROADMAP заявлены команды: `validate` (проверка конфига), `doctor` (диагностика
настройки), `demo` (демо-вывод).

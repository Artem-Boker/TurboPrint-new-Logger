# Командная строка

```bash
pip install "TurboPrint-logger[cli]"
```

Команды `turboprint` и `tp` равнозначны; работает и `python -m turboprint_logger`.

| Команда                              | Что делает                             |
| ------------------------------------ | -------------------------------------- |
| `tp version`                         | версии библиотеки и CLI                |
| `tp demo levels [--columns N]`       | таблица стандартных уровней            |
| `tp demo processing`                 | демонстрация порядка обработки         |
| `tp demo processing --update-record` | то же с изменением записи процессорами |
| `tp watch [--depth N] [--all]`       | дерево зависимостей пакета             |
| `tp config …`                        | пока не реализовано                    |

`--help` доступен у каждой команды.

## watch

```bash
tp watch                 # зависимости с версиями, глубина 3
tp watch --depth 1       # только сам пакет и прямые зависимости
tp watch --all           # также extras и необязательные пакеты
```

Читает метаданные установленного пакета один раз; за изменениями не следит.

## config

Подкоманды `diff`, `doctor`, `format`, `generate`, `inspect`, `lint`, `merge`,
`migrate`, `plugins`, `show`, `tree`, `validate` — заглушки и печатают
`to be continued...`.

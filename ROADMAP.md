- [ ] CI Python 3.14: `pytest`, `ruff`, `ty`, `bandit`,
      `pip-audit`.
- [ ] Добавить `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`.
- [ ] `TimestampProcessor` и `ExceptionProcessor`.
- [ ] Межпроцессная блокировка ротации файлов (file locks).
- [ ] Настраиваемая временная зона для `TimedRotatingFileHandler`.
- [ ] Форматтер исключений с полным traceback и цепочкой `__cause__`.
- [ ] Расширить `RegexFormatter`: именованные группы, доступ к полям записи.
- [ ] Редактирование текста сообщений в `SecurityProcessor` (regex-паттерны,
      allowlist, вложенные структуры).
- [ ] JSON Schema для YAML/JSON-конфигурации.
- [ ] CLI: `turboprint-logger validate`, `turboprint-logger doctor`,
      `turboprint-logger demo`.
- [ ] Слоистая конфигурация: defaults → файл → переменные окружения → код.
- [ ] Интерполяция `${ENV}` и `${ENV:default}` в конфиге.
- [ ] Гранулярная горячая перезагрузка: добавлять/удалять только
      изменившиеся компоненты, не пересоздавая всё.
- [ ] Автозагрузка entry points по флагу.
- [ ] Понятные сообщения об ошибках конфигурации с указанием пути к ключу.
- [ ] `__log__`-адаптеры для dataclass, Pydantic, attrs
- [ ] Полная локализация сообщений об ошибках (`ru_RU`, `en_US`)

#### [ ] `TimestampProcessor`

```python
TimestampProcessor(
    field: str = "timestamp",
    *,
    format: Literal["iso", "epoch"] | Callable[[datetime], object] = "iso",
    utc: bool = True,
)
```

- Источник — `record.date_time`; `"iso"` → ISO-8601, `"epoch"` → секунды float.

#### [ ] `ExceptionProcessor`

```python
ExceptionProcessor(
    field: str = "exception",
    *,
    include_traceback: bool = True,
    max_frames: int | None = None,
    chain: bool = True,
)
```

- Читает `record.exception_info`; кладёт `dict`: `type`, `module`, `message`, `traceback`, при `chain=True` — `cause`/`context`.

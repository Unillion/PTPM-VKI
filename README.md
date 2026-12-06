# Лабораторная работа: Парсинг и тестирование на Python

Проект реализует автоматизированный сбор данных с веб-страниц форума (парсинг),
хранение данных в SQLite и автоматизированное тестирование с `unittest`.

## Структура проекта

```
lab_parser_unittest/
├── .gitignore
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py      # Пакет: экспорт DatabaseRepository и ForumParser
│   ├── database.py      # Модуль 1: класс DatabaseRepository (SQLite)
│   └── parser.py        # Модуль 2: класс ForumParser (requests + BeautifulSoup4)
└── tests/
    ├── __init__.py
    ├── fixtures/
    │   └── forum_page.html   # HTML-слепок страницы форума для тестов парсера
    ├── test_database.py # Тесты репозитория БД
    └── test_parser.py   # Тесты парсера
```

## Модули

### Модуль 1: `DatabaseRepository` (src/database.py)

БД SQLite с таблицей `comments`:

| Поле     | Тип              | Описание                                      |
|----------|------------------|-----------------------------------------------|
| id       | INTEGER PRIMARY KEY | уникальный ID сообщения с форума            |
| name     | TEXT NOT NULL    | логин пользователя (до 256 символов)          |
| message  | TEXT NOT NULL    | текст сообщения с HTML-разметкой (до 8096)    |

Методы: `get_by_id`, `get_by_name`, `add`, `update`, `delete`.
Все методы выполняют валидацию типов и длин строк перед обращением к БД.

### Модуль 2: `ForumParser` (src/parser.py)

- Скачивает страницы через `requests` с заголовком `User-Agent`.
- Разбирает HTML через `BeautifulSoup` (парсер `lxml`).
- `parse_page(url)` извлекает ID сообщения, логин автора и текст сообщения
  (с сохранением внутренней HTML-разметки).
- `save_to_db(parsed_data, repository)` сохраняет данные через репозиторий.

### Модуль 3: тесты (tests/)

- `test_database.py` — по 2+ тест-кейса на каждый метод репозитория.
- `test_parser.py` — тесты парсера на сохранённом HTML-слепке
  (`tests/fixtures/forum_page.html`), без зависимости от сети
  (HTTP-запросы в тестах замоканы через `unittest.mock`).

## Установка и запуск

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

pip install requests beautifulsoup4 lxml
pip freeze > requirements.txt
```

## Запуск тестов

```bash
python -m unittest discover -s tests
```

## Пример использования

```python
from src import DatabaseRepository, ForumParser

repo = DatabaseRepository("data/forum.db")
parser = ForumParser()

parsed = parser.parse_page("https://example.com/forum/topic")
saved = parser.save_to_db(parsed, repo)
print(f"Сохранено записей: {saved}")

parser.close()
repo.close()
```

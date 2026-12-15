# Лабораторная работа №5: парсинг и тестирование

- `src/database.py` — класс `DatabaseRepository` (SQLite, таблица `comments`)
- `src/parser.py` — класс `ForumParser` (requests + BeautifulSoup)
- `tests/` — тесты unittest, HTML-слепок страницы лежит в `tests/fixtures/`

Установка: `pip install -r requirements.txt`
Запуск тестов: `python -m unittest discover -s tests`

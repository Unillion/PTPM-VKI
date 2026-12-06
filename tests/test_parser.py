"""Тесты парсера (ForumParser) на заранее сохранённом HTML-слепке."""

import unittest
import sys
import os
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.parser import ForumParser
from src.database import DatabaseRepository

FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "forum_page.html")


def load_fixture() -> str:
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        return f.read()


class TestForumParser(unittest.TestCase):
    """Тесты парсера на фикстуре — без зависимости от сети."""

    def setUp(self):
        self.parser = ForumParser()
        self.html = load_fixture()

    def tearDown(self):
        self.parser.close()

    # ---------- parse_html ----------

    def test_parse_html_extracts_all_comments(self):
        """Парсер извлекает все сообщения из сохранённого HTML-слепка."""
        parsed = self.parser.parse_html(self.html)
        self.assertEqual(len(parsed), 3)
        self.assertEqual([item["id"] for item in parsed], [101, 102, 103])

    def test_parse_html_extracts_names_and_messages(self):
        """Парсер корректно извлекает логины и текст сообщений."""
        parsed = self.parser.parse_html(self.html)
        first = parsed[0]
        self.assertEqual(first["name"], "ivan_petrov")
        self.assertIn("<b>requests</b>", first["message"])  # HTML-разметка сохранена

    def test_parse_html_empty_page(self):
        """Страница без сообщений даёт пустой список без ошибок."""
        self.assertEqual(self.parser.parse_html("<html><body></body></html>"), [])

    # ---------- parse_page (HTTP замокан) ----------

    def test_parse_page_uses_user_agent_and_parses(self):
        """parse_page отправляет заголовки User-Agent и разбирает ответ."""
        with patch.object(self.parser._session, "get") as mock_get:
            mock_get.return_value.text = self.html
            mock_get.return_value.raise_for_status = lambda: None
            parsed = self.parser.parse_page("http://example.com/forum")
        self.assertEqual(len(parsed), 3)
        # Проверяем, что в сессии установлен заголовок User-Agent
        self.assertIn("User-Agent", self.parser._session.headers)

    # ---------- save_to_db ----------

    def test_save_to_db_saves_all_records(self):
        """save_to_db сохраняет все распарсенные сообщения в репозиторий."""
        repo = DatabaseRepository(":memory:")
        parsed = self.parser.parse_html(self.html)
        saved = self.parser.save_to_db(parsed, repo)
        self.assertEqual(saved, 3)
        self.assertEqual(repo.count(), 3)
        self.assertEqual(repo.get_by_id(101)["name"], "ivan_petrov")
        repo.close()

    def test_save_to_db_skips_duplicates(self):
        """save_to_db пропускает дубли ID, не падая с ошибкой."""
        repo = DatabaseRepository(":memory:")
        repo.add(101, "ivan_petrov", "Уже есть")
        parsed = self.parser.parse_html(self.html)
        saved = self.parser.save_to_db(parsed, repo)
        self.assertEqual(saved, 2)  # 101-й пропущен как дубль
        self.assertEqual(repo.count(), 3)
        repo.close()


if __name__ == "__main__":
    unittest.main()

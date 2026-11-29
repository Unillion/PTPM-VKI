"""Модульные тесты класса RegistrationDatabase (SQLite в памяти)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from database import RegistrationDatabase


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.db = RegistrationDatabase(":memory:")

    def tearDown(self):
        self.db.close()

    def test_add_and_get_record(self):
        """Добавленная запись читается обратно со всеми полями."""
        self.db.add_record("user_01", "Пароль1!", "Пароль1!",
                           "Регистрация успешна")
        record = self.db.get_record("user_01", "Пароль1!", "Пароль1!")

        self.assertIsNotNone(record)
        self.assertEqual(record["login"], "user_01")
        self.assertEqual(record["result"], "Регистрация успешна")
        self.assertIsNone(record["error"])

    def test_get_missing_record_returns_none(self):
        """Запрос несуществующей записи возвращает None."""
        self.assertIsNone(self.db.get_record("ghost", "x", "y"))

    def test_record_with_error_is_stored(self):
        """Сообщение об ошибке сохраняется вместе с записью."""
        self.db.add_record("admin", "Пароль1!", "Пароль1!",
                           "Ошибка регистрации", "Логин в чёрном списке")
        record = self.db.get_record("admin", "Пароль1!", "Пароль1!")

        self.assertEqual(record["error"], "Логин в чёрном списке")

    def test_delete_record(self):
        """Удаление существующей записи возвращает True, повторное — False."""
        self.db.add_record("user_02", "Пароль1!", "Пароль1!", "ok")

        self.assertTrue(self.db.delete_record("user_02", "Пароль1!", "Пароль1!"))
        self.assertIsNone(self.db.get_record("user_02", "Пароль1!", "Пароль1!"))
        self.assertFalse(self.db.delete_record("user_02", "Пароль1!", "Пароль1!"))


if __name__ == "__main__":
    unittest.main(verbosity=2)

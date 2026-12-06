"""Тесты репозитория базы данных (DatabaseRepository)."""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):
    """Тесты методов репозитория БД с использованием БД в памяти."""

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # ---------- add ----------

    def test_add_success(self):
        """Успешное добавление корректной записи."""
        result = self.repo.add(1, "ivan", "<p>Привет!</p>")
        self.assertTrue(result)
        self.assertEqual(self.repo.count(), 1)

    def test_add_duplicate_id_raises(self):
        """Повторное добавление с тем же ID выбрасывает ValueError."""
        self.repo.add(1, "ivan", "Первый пост")
        with self.assertRaises(ValueError):
            self.repo.add(1, "maria", "Дубль ID")

    def test_add_name_too_long(self):
        """Имя длиннее 256 символов отклоняется."""
        with self.assertRaises(ValueError):
            self.repo.add(2, "a" * 257, "text")

    def test_add_message_too_long(self):
        """Сообщение длиннее 8096 символов отклоняется."""
        with self.assertRaises(ValueError):
            self.repo.add(2, "ivan", "a" * 8097)

    def test_add_invalid_types(self):
        """Неверный тип ID отклоняется TypeError."""
        with self.assertRaises(TypeError):
            self.repo.add("abc", "ivan", "text")

    # ---------- get_by_id ----------

    def test_get_by_id_existing(self):
        """Возвращает словарь записи по существующему ID."""
        self.repo.add(10, "ivan", "<b>Привет</b>")
        record = self.repo.get_by_id(10)
        self.assertEqual(record["id"], 10)
        self.assertEqual(record["name"], "ivan")
        self.assertEqual(record["message"], "<b>Привет</b>")

    def test_get_by_id_missing_returns_none(self):
        """Возвращает None для несуществующего ID."""
        self.assertIsNone(self.repo.get_by_id(999))

    # ---------- get_by_name ----------

    def test_get_by_name_multiple_records(self):
        """Возвращает все записи конкретного пользователя."""
        self.repo.add(1, "ivan", "Пост 1")
        self.repo.add(2, "ivan", "Пост 2")
        self.repo.add(3, "maria", "Пост 3")
        records = self.repo.get_by_name("ivan")
        self.assertEqual(len(records), 2)
        self.assertEqual([r["id"] for r in records], [1, 2])

    def test_get_by_name_no_records(self):
        """Возвращает пустой список для неизвестного пользователя."""
        self.repo.add(1, "ivan", "Пост 1")
        self.assertEqual(self.repo.get_by_name("unknown"), [])

    # ---------- update ----------

    def test_update_success(self):
        """Успешное обновление message существующей записи."""
        self.repo.add(5, "ivan", "Старый текст")
        result = self.repo.update(5, "<i>Новый текст</i>")
        self.assertTrue(result)
        self.assertEqual(self.repo.get_by_id(5)["message"], "<i>Новый текст</i>")

    def test_update_missing_id_raises(self):
        """Обновление несуществующего ID выбрасывает ValueError."""
        with self.assertRaises(ValueError):
            self.repo.update(777, "Текст")

    def test_update_message_too_long(self):
        """Слишком длинное новое сообщение отклоняется."""
        self.repo.add(5, "ivan", "Старый текст")
        with self.assertRaises(ValueError):
            self.repo.update(5, "x" * 8097)

    # ---------- delete ----------

    def test_delete_success(self):
        """Успешное удаление существующей записи."""
        self.repo.add(8, "ivan", "Удаляемый пост")
        result = self.repo.delete(8)
        self.assertTrue(result)
        self.assertIsNone(self.repo.get_by_id(8))

    def test_delete_missing_id_raises(self):
        """Удаление несуществующего ID выбрасывает ValueError."""
        with self.assertRaises(ValueError):
            self.repo.delete(12345)


if __name__ == "__main__":
    unittest.main()

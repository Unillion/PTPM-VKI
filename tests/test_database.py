
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()


    def test_add_success(self):
        result = self.repo.add(1, "ivan", "<p>Привет!</p>")
        self.assertTrue(result)
        self.assertEqual(self.repo.count(), 1)

    def test_add_duplicate_id_raises(self):
        self.repo.add(1, "ivan", "Первый пост")
        with self.assertRaises(ValueError):
            self.repo.add(1, "maria", "Дубль ID")

    def test_add_name_too_long(self):
        with self.assertRaises(ValueError):
            self.repo.add(2, "a" * 257, "text")

    def test_add_message_too_long(self):
        with self.assertRaises(ValueError):
            self.repo.add(2, "ivan", "a" * 8097)

    def test_add_invalid_types(self):
        with self.assertRaises(TypeError):
            self.repo.add("abc", "ivan", "text")


    def test_get_by_id_existing(self):
        self.repo.add(10, "ivan", "<b>Привет</b>")
        record = self.repo.get_by_id(10)
        self.assertEqual(record["id"], 10)
        self.assertEqual(record["name"], "ivan")
        self.assertEqual(record["message"], "<b>Привет</b>")

    def test_get_by_id_missing_returns_none(self):
        self.assertIsNone(self.repo.get_by_id(999))


    def test_get_by_name_multiple_records(self):
        self.repo.add(1, "ivan", "Пост 1")
        self.repo.add(2, "ivan", "Пост 2")
        self.repo.add(3, "maria", "Пост 3")
        records = self.repo.get_by_name("ivan")
        self.assertEqual(len(records), 2)
        self.assertEqual([r["id"] for r in records], [1, 2])

    def test_get_by_name_no_records(self):
        self.repo.add(1, "ivan", "Пост 1")
        self.assertEqual(self.repo.get_by_name("unknown"), [])


    def test_update_success(self):
        self.repo.add(5, "ivan", "Старый текст")
        result = self.repo.update(5, "<i>Новый текст</i>")
        self.assertTrue(result)
        self.assertEqual(self.repo.get_by_id(5)["message"], "<i>Новый текст</i>")

    def test_update_missing_id_raises(self):
        with self.assertRaises(ValueError):
            self.repo.update(777, "Текст")

    def test_update_message_too_long(self):
        self.repo.add(5, "ivan", "Старый текст")
        with self.assertRaises(ValueError):
            self.repo.update(5, "x" * 8097)


    def test_delete_success(self):
        self.repo.add(8, "ivan", "Удаляемый пост")
        result = self.repo.delete(8)
        self.assertTrue(result)
        self.assertIsNone(self.repo.get_by_id(8))

    def test_delete_missing_id_raises(self):
        with self.assertRaises(ValueError):
            self.repo.delete(12345)


if __name__ == "__main__":
    unittest.main()

"""Модуль работы с базой данных SQLite (таблица comments)."""

import sqlite3
import os


class DatabaseRepository:
    """Репозиторий для работы с таблицей comments в SQLite.

    Принимает путь к файлу БД или ':memory:' для тестов.
    """

    MAX_NAME_LENGTH = 256
    MAX_MESSAGE_LENGTH = 8096

    def __init__(self, db_path: str = ":memory:"):
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        self._connection = sqlite3.connect(db_path)
        self._connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                message TEXT NOT NULL
            )
            """
        )
        self._connection.commit()

    # ---------- валидация ----------

    def _validate_id(self, comment_id) -> None:
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise TypeError("comment_id должен быть целым числом (int)")
        if comment_id <= 0:
            raise ValueError("comment_id должен быть положительным числом")

    def _validate_name(self, name) -> None:
        if not isinstance(name, str):
            raise TypeError("name должен быть строкой (str)")
        if not name.strip():
            raise ValueError("name не может быть пустой строкой")
        if len(name) > self.MAX_NAME_LENGTH:
            raise ValueError(
                f"name превышает максимальную длину {self.MAX_NAME_LENGTH} символов"
            )

    def _validate_message(self, message) -> None:
        if not isinstance(message, str):
            raise TypeError("message должен быть строкой (str)")
        if len(message) > self.MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"message превышает максимальную длину {self.MAX_MESSAGE_LENGTH} символов"
            )

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict:
        return {"id": row["id"], "name": row["name"], "message": row["message"]}

    # ---------- обязательные методы интерфейса ----------

    def get_by_id(self, comment_id: int) -> dict | None:
        """Возвращает запись по ID в виде словаря или None, если записи нет."""
        self._validate_id(comment_id)
        row = self._connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        ).fetchone()
        return self._row_to_dict(row) if row else None

    def get_by_name(self, username: str) -> list:
        """Возвращает список всех записей пользователя с заданным логином."""
        self._validate_name(username)
        rows = self._connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        ).fetchall()
        return [self._row_to_dict(row) for row in rows]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """Добавляет запись с валидацией типов и длин строк.

        Возвращает True при успехе. При дублировании ID выбрасывает ValueError.
        """
        self._validate_id(comment_id)
        self._validate_name(username)
        self._validate_message(message)
        try:
            self._connection.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message),
            )
            self._connection.commit()
        except sqlite3.IntegrityError:
            raise ValueError(f"Запись с id={comment_id} уже существует")
        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        """Изменяет message существующей записи. Возвращает True при успехе.

        Если запись не найдена — выбрасывает ValueError.
        """
        self._validate_id(comment_id)
        self._validate_message(new_message)
        cursor = self._connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self._connection.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True

    def delete(self, comment_id: int) -> bool:
        """Удаляет запись по ID. Возвращает True при успехе.

        Если запись не найдена — выбрасывает ValueError.
        """
        self._validate_id(comment_id)
        cursor = self._connection.execute(
            "DELETE FROM comments WHERE id = ?", (comment_id,)
        )
        self._connection.commit()
        if cursor.rowcount == 0:
            raise ValueError(f"Запись с id={comment_id} не найдена")
        return True

    # ---------- служебные ----------

    def count(self) -> int:
        """Возвращает общее количество записей."""
        return self._connection.execute("SELECT COUNT(*) FROM comments").fetchone()[0]

    def close(self) -> None:
        """Закрывает соединение с БД."""
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

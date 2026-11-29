"""Класс работы с базой данных (SQLite).

Одна запись содержит: логин, пароль, подтверждение пароля,
результат авторизации и сообщение об ошибке (если она есть).
Запись идентифицируется по тройке (логин, пароль, подтверждение).
"""

import sqlite3


class RegistrationDatabase:
    """Репозиторий результатов регистрации на SQLite."""

    def __init__(self, db_path: str = ":memory:"):
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registrations (
                login    TEXT NOT NULL,
                password TEXT NOT NULL,
                confirm  TEXT NOT NULL,
                result   TEXT NOT NULL,
                error    TEXT,
                PRIMARY KEY (login, password, confirm)
            )
            """
        )
        self._conn.commit()

    def add_record(self, login: str, password: str, confirm: str,
                   result: str, error: str | None = None) -> None:
        """Добавить запись в БД."""
        self._conn.execute(
            "INSERT OR REPLACE INTO registrations "
            "(login, password, confirm, result, error) VALUES (?, ?, ?, ?, ?)",
            (login, password, confirm, result, error),
        )
        self._conn.commit()

    def get_record(self, login: str, password: str, confirm: str) -> dict | None:
        """Получить запись по тройке (логин, пароль, подтверждение).

        :return: словарь с полями записи или None, если записи нет.
        """
        row = self._conn.execute(
            "SELECT login, password, confirm, result, error "
            "FROM registrations WHERE login = ? AND password = ? AND confirm = ?",
            (login, password, confirm),
        ).fetchone()
        return dict(row) if row else None

    def delete_record(self, login: str, password: str, confirm: str) -> bool:
        """Удалить запись. :return: True, если запись существовала."""
        cur = self._conn.execute(
            "DELETE FROM registrations "
            "WHERE login = ? AND password = ? AND confirm = ?",
            (login, password, confirm),
        )
        self._conn.commit()
        return cur.rowcount > 0

    def close(self) -> None:
        self._conn.close()

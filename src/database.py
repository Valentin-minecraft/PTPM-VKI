import sqlite3

MAX_NAME_LEN = 256
MAX_MESSAGE_LEN = 8096


class DuplicateIdError(Exception):
    """Запись с таким id уже есть в БД."""


class DatabaseRepository:
    """Работа с таблицей comments (id, name, message)."""

    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                message TEXT NOT NULL)"""
        )

    @staticmethod
    def _check_id(comment_id):
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise ValueError("id должен быть целым числом")

    @staticmethod
    def _check_name(username):
        if not isinstance(username, str) or not username:
            raise ValueError("name должен быть непустой строкой")
        if len(username) > MAX_NAME_LEN:
            raise ValueError(f"name длиннее {MAX_NAME_LEN} символов")

    @staticmethod
    def _check_message(message):
        if not isinstance(message, str) or not message:
            raise ValueError("message должен быть непустой строкой")
        if len(message) > MAX_MESSAGE_LEN:
            raise ValueError(f"message длиннее {MAX_MESSAGE_LEN} символов")

    @staticmethod
    def _to_dict(row):
        return {"id": row[0], "name": row[1], "message": row[2]}

    def get_by_id(self, comment_id: int):
        row = self.conn.execute(
            "SELECT id, name, message FROM comments WHERE id = ?", (comment_id,)
        ).fetchone()
        return None if row is None else self._to_dict(row)

    def get_by_name(self, username: str) -> list:
        rows = self.conn.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id", (username,)
        ).fetchall()
        return [self._to_dict(r) for r in rows]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        self._check_id(comment_id)
        self._check_name(username)
        self._check_message(message)
        try:
            self.conn.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message),
            )
        except sqlite3.IntegrityError:
            raise DuplicateIdError(f"Запись с id={comment_id} уже существует")
        self.conn.commit()
        return True

    def update(self, comment_id: int, new_message: str) -> bool:
        """True, если запись изменена; False, если записи с таким id нет."""
        self._check_id(comment_id)
        self._check_message(new_message)
        cursor = self.conn.execute(
            "UPDATE comments SET message = ? WHERE id = ?", (new_message, comment_id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        """True, если запись удалена; False, если записи с таким id нет."""
        cursor = self.conn.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def close(self):
        self.conn.close()

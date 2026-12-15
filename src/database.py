import sqlite3


class Database:
    """Класс работы с БД (SQLite). Запись определяется логином, паролем и подтверждением."""

    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS users (
                login TEXT, password TEXT, confirm TEXT,
                result INTEGER, error TEXT,
                PRIMARY KEY (login, password, confirm))"""
        )

    def add_record(self, login, password, confirm, result, error=""):
        self.conn.execute(
            "INSERT OR REPLACE INTO users VALUES (?, ?, ?, ?, ?)",
            (login, password, confirm, int(result), error),
        )
        self.conn.commit()

    def get_record(self, login, password, confirm):
        """Возвращает (result, error) или None, если записи нет."""
        row = self.conn.execute(
            "SELECT result, error FROM users WHERE login=? AND password=? AND confirm=?",
            (login, password, confirm),
        ).fetchone()
        if row is None:
            return None
        return bool(row[0]), row[1]

    def delete_record(self, login, password, confirm):
        self.conn.execute(
            "DELETE FROM users WHERE login=? AND password=? AND confirm=?",
            (login, password, confirm),
        )
        self.conn.commit()

    def close(self):
        self.conn.close()

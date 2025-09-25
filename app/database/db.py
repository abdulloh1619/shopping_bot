import sqlite3
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, file_name: str = "bot.db"):
        self.path = Path(file_name)
        self._ensure_db()

    def _get_conn(self):
        return sqlite3.connect(self.path)

    def _ensure_db(self):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    full_name TEXT,
                    username TEXT,
                    phone TEXT,
                    is_admin INTEGER DEFAULT 0,
                    created_at TEXT
                )
                '''
            )
            con.commit()

    # --- Users ---
    def upsert_user(self, user_id: int, full_name: str, username: str = None, phone: str = None, is_admin: bool = False):
        with self._get_conn() as con:
            cur = con.cursor()
            now = datetime.utcnow().isoformat()
            cur.execute(
                '''
                INSERT INTO users(user_id, full_name, username, phone, is_admin, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    full_name=excluded.full_name,
                    username=excluded.username,
                    phone=COALESCE(excluded.phone, phone),
                    is_admin=excluded.is_admin
                ''',
                (user_id, full_name, username, phone, int(is_admin), now)
            )
            con.commit()

    def get_user(self, user_id: int):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute("SELECT user_id, full_name, username, phone, is_admin, created_at FROM users WHERE user_id = ?", (user_id,))
            row = cur.fetchone()
            if not row:
                return None
            keys = ["user_id", "full_name", "username", "phone", "is_admin", "created_at"]
            return dict(zip(keys, row))
import sqlite3
from pathlib import Path


class MemoryStore:
    def __init__(self, db_path: str) -> None:
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def add(self, user_id: int, role: str, content: str) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)",
                (user_id, role, content),
            )

    def history(self, user_id: int, limit: int = 12) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT role, content FROM messages
            WHERE user_id = ?
            ORDER BY id DESC LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        rows.reverse()
        return [{"role": r, "content": c} for r, c in rows]

    def clear(self, user_id: int) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
          

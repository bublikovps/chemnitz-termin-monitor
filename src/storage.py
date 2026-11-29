import sqlite3
from datetime import datetime
from config.settings import DB_PATH
import logging

logger = logging.getLogger(__name__)


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checked_at TEXT NOT NULL,
                available INTEGER NOT NULL,
                message TEXT,
                url TEXT,
                notified INTEGER DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS last_status (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                available INTEGER NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()


def get_last_status() -> bool | None:
    """True = был available, False = не было, None = ещё не проверяли"""
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT available FROM last_status WHERE id = 1").fetchone()
        return bool(row[0]) if row else None



def save_check(
    available: bool,
    message: str,
    url: str,
    notified: bool = False,
    update_status: bool = True,
):
    now = datetime.now().isoformat(timespec="seconds")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO checks
            (checked_at, available, message, url, notified)
            VALUES (?, ?, ?, ?, ?)
            """,
            (now, int(available), message, url, int(notified)),
        )

        if update_status:
            conn.execute(
                """
                INSERT INTO last_status (id, available, updated_at)
                VALUES (1, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    available = excluded.available,
                    updated_at = excluded.updated_at
                """,
                (int(available), now),
            )

        conn.commit()

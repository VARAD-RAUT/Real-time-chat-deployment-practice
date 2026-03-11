import os
import sqlite3
from typing import Dict, List

DB_PATH = os.getenv("CHAT_DB") or os.path.join(os.path.dirname(__file__), "chat.db")


def init_db(db_path: str = None) -> None:
    path = db_path or DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def save_message_sync(username: str, message: str, timestamp: str, db_path: str = None) -> None:
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO messages (username, message, timestamp) VALUES (?, ?, ?)",
        (username, message, timestamp),
    )
    conn.commit()
    conn.close()


def get_last_messages_sync(limit: int = 20, db_path: str = None) -> List[Dict[str, str]]:
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, message, timestamp FROM messages ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = cur.fetchall()
    conn.close()
    # return oldest -> newest
    rows.reverse()
    return [
        {"id": r[0], "username": r[1], "message": r[2], "timestamp": r[3]} for r in rows
    ]

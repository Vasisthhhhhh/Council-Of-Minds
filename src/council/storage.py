import json
import sqlite3
from pathlib import Path
from .schemas import DeliberationResult

class HistoryStore:
    def __init__(self, db_path: str):
        self.path = Path(db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS deliberations (
                id TEXT PRIMARY KEY, created_at TEXT NOT NULL, question TEXT NOT NULL,
                provider TEXT NOT NULL, confidence REAL NOT NULL, payload TEXT NOT NULL
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT, deliberation_id TEXT NOT NULL,
                note TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )""")

    def _connect(self):
        return sqlite3.connect(self.path)

    def save(self, result: DeliberationResult):
        with self._connect() as conn:
            conn.execute("INSERT OR REPLACE INTO deliberations VALUES (?, ?, ?, ?, ?, ?)",
                (result.id, result.created_at.isoformat(), result.question, result.provider,
                 result.confidence, result.model_dump_json()))

    def list(self, limit: int = 30):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, created_at, question, provider, confidence FROM deliberations "
                "ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [{"id": r[0], "created_at": r[1], "question": r[2],
                 "provider": r[3], "confidence": r[4]} for r in rows]

    def get(self, item_id: str):
        with self._connect() as conn:
            row = conn.execute("SELECT payload FROM deliberations WHERE id=?", (item_id,)).fetchone()
        return DeliberationResult.model_validate_json(row[0]) if row else None

    def add_note(self, item_id: str, note: str):
        with self._connect() as conn:
            conn.execute("INSERT INTO notes (deliberation_id, note) VALUES (?, ?)", (item_id, note))

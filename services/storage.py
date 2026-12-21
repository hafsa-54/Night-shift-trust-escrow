import json
import sqlite3
from pathlib import Path
from typing import Any


class EventStore:
    def __init__(self, db_path: str = "state/events.db"):
        self.db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        conn = self._connect()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS job_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT NOT NULL,
                status TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    def save_event(self, job_id: str, status: str, payload: dict[str, Any]) -> int:
        raw = json.dumps(payload)
        try:
            conn = self._connect()
            cur = conn.execute(
                "INSERT INTO job_events (job_id, status, payload_json) VALUES (?, ?, ?)",
                (job_id, status, raw),
            )
            conn.commit()
            row_id = cur.lastrowid or 0
            conn.close()
            return row_id
        except:
            pass
        return 0

    def list_by_status(self, status: str, limit: int = 50) -> list[dict[str, Any]]:
        try:
            conn = self._connect()
            rows = conn.execute(
                "SELECT id, job_id, status, payload_json FROM job_events WHERE status = ? ORDER BY id DESC LIMIT ?",
                (status, limit),
            ).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception:
            return []

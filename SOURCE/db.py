import json
import sqlite3
from pathlib import Path
from typing import Any

from SOURCE.config import DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn
    

def init_db(db_path: Path = DB_PATH) -> None:
    schema_sql = """
    CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        content TEXT NOT NULL,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trace_id TEXT NOT NULL,
        tool_name TEXT NOT NULL,
        args_json TEXT NOT NULL,
        status TEXT NOT NULL,
        latency_ms INTEGER NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """
    with get_connection(db_path) as conn:
        conn.executescript(schema_sql)
        conn.commit()


def add_memory(category: str, content: str, db_path: Path = DB_PATH) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO memories (category, content) VALUES (?, ?)",
            (category, content.strip()),
        )
        conn.commit()
        return int(cur.lastrowid)


def list_memories(limit: int = 20, db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT id, category, content, updated_at FROM memories ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def log_audit(
    trace_id: str,
    tool_name: str,
    args: dict[str, Any],
    status: str,
    latency_ms: int,
    db_path: Path = DB_PATH,
) -> int:
    payload = json.dumps(args, ensure_ascii=False)
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO audit_logs (trace_id, tool_name, args_json, status, latency_ms)
            VALUES (?, ?, ?, ?, ?)
            """,
            (trace_id, tool_name, payload, status, latency_ms),
        )
        conn.commit()
        return int(cur.lastrowid)
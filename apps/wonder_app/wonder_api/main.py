from datetime import datetime, timezone
from pathlib import Path
import os
import sqlite3
import sys

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

CURRENT_DIR = Path(__file__).resolve().parent
REPO_ROOT = CURRENT_DIR.parents[2]
SOURCE_DIR = REPO_ROOT / "SOURCE"
WORKSPACE_DIR = REPO_ROOT / "WORKSPACE"

for p in (str(REPO_ROOT), str(SOURCE_DIR), str(CURRENT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from .llm_adapter import generate_wonder_reply
except ImportError:
    from llm_adapter import generate_wonder_reply

try:
    import guardrails as core_guardrails  # pyright: ignore[reportMissingImports]
except ImportError:
    core_guardrails = None

app = FastAPI(title="WONDER API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Dev lokal saja; batasi origin saat produksi
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEFAULT_DB_PATH = CURRENT_DIR / "wonder.db"
DB_PATH = Path(os.getenv("WONDER_DB_PATH", str(DEFAULT_DB_PATH)))


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS wonder_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                reply TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class WonderRequest(BaseModel):
    message: str
    preset: str | None = None
    file_path: str | None = None


def _evaluate_guardrails(message: str, file_path: str | None = None) -> tuple[bool, bool, str]:
    """Return (allowed, needs_confirmation, reason)."""
    text = (message or "").strip()
    if not text:
        return False, False, "Pesan tidak boleh kosong."
    if len(text) > 4000:
        return False, False, "Pesan terlalu panjang (maksimal 4000 karakter)."

    if file_path:
        if core_guardrails is None:
            return False, False, "Modul guardrails.py tidak ditemukan."
        try:
            safe_path = core_guardrails.resolve_safe_path(WORKSPACE_DIR, file_path)
            core_guardrails.validate_readable_file(safe_path)
        except (ValueError, FileNotFoundError) as exc:
            return False, False, str(exc)

    lowered = text.lower()
    risky_tokens = ("rm -rf", "drop table", "format c:", "hapus semua", "kirim email", "submit spada")
    if any(tok in lowered for tok in risky_tokens):
        return False, True, "Aksi berisiko terdeteksi; butuh konfirmasi y/n sebelum dijalankan."

    return True, False, ""


@app.get("/health")
def health():
    return {"status": "ok", "service": "wonder-fastapi"}


@app.post("/wonder")
def wonder(req: WonderRequest):
    init_db()
    allowed, needs_confirmation, reason = _evaluate_guardrails(req.message, file_path=req.file_path)
    created_at = datetime.now(timezone.utc).isoformat()
    preset_used = req.preset or os.getenv("WONDER_DEFAULT_PRESET", "default")

    if not req.message.strip():
        raise HTTPException(status_code=400, detail=reason)

    if not allowed:
        reply = f"[GUARDRAILS] {reason}"
        provider = "guardrails_block"
    else:
        reply, provider = generate_wonder_reply(req.message, preset=req.preset)

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO wonder_history (message, reply, created_at)
            VALUES (?, ?, ?)
            """,
            (req.message, reply, created_at),
        )
        conn.commit()
        record_id = cursor.lastrowid

    return {
        "id": record_id,
        "reply": reply,
        "provider": provider,
        "preset": preset_used,
        "allowed": allowed,
        "needs_confirmation": needs_confirmation,
        "created_at": created_at,
    }


@app.get("/history")
def get_history(limit: int = Query(default=50, ge=1, le=200)):
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, message, reply, created_at
            FROM wonder_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    items = [dict(row) for row in reversed(rows)]
    return {"items": items}
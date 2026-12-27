from pathlib import Path
import json
import os

BASE_DIR = Path(__file__).resolve().parent.parent

WORKSPACE_DIR = BASE_DIR / os.getenv("WORKSPACE_DIR", "WORKSPACE")
DATA_DIR = BASE_DIR / "DATA"
DB_PATH = BASE_DIR / os.getenv("DB_PATH", "DATA/jarvis.db")
PROFILES_PATH = DATA_DIR / "profiles.json"
PERMISSIONS_PATH = DATA_DIR / "permissions.json"
MAX_READ_CHARS = 4000

DEFAULT_PROFILES = {
    "active": "kampus",
    "profiles": {
        "kampus": {
            "name": "WONDER",
            "style": "",
            "voice_provider": "local",
            "voice_id": "id_ID-default",
            "voice_reply": False,
        },
        "fokus": {
            "name": "WONDER",
            "style": "",
            "voice_provider": "elevenlabs",
            "voice_id": "",
            "voice_reply": True,
        },
        "ngobrol": {
            "name": "WONDER",
            "style": "",
            "voice_provider": "elevenlabs",
            "voice_id": "",
            "voice_reply": True,
        },
    },
}

DEFAULT_PERMISSIONS = {
    "allow_workspace_read": True,
    "allow_memory_write": True,
    "allow_alarms": False,
    "allow_browser_actions": False,
    "allowed_domains": [],
    "require_confirmation_for": ["submit_form", "send_message", "delete_file"],
}


def _load_json(path: Path, fallback: dict) -> dict:
    if not path.exists():
        return fallback
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback


def _save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def load_profiles() -> dict:
    return _load_json(PROFILES_PATH, DEFAULT_PROFILES)


def save_profiles(data: dict) -> None:
    _save_json(PROFILES_PATH, data)


def load_permissions() -> dict:
    return _load_json(PERMISSIONS_PATH, DEFAULT_PERMISSIONS)


def save_permissions(data: dict) -> None:
    _save_json(PERMISSIONS_PATH, data)
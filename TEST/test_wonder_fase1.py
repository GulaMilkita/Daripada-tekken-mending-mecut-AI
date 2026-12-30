from pathlib import Path
import importlib
import sys

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = REPO_ROOT / "SOURCE"
API_DIR = REPO_ROOT / "apps" / "wonder_app" / "wonder_api"

for p in (str(REPO_ROOT), str(SOURCE_DIR), str(API_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)


def _load_api_with_temp_db(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "test_wonder.db"
    monkeypatch.setenv("WONDER_DB_PATH", str(db_file))
    monkeypatch.setenv("WONDER_LLM_PROVIDER", "echo")

    for mod_name in ("apps.wonder_app.wonder_api.main", "main"):
        sys.modules.pop(mod_name, None)

    module = importlib.import_module("apps.wonder_app.wonder_api.main")
    return module, TestClient(module.app)


def test_health_and_wonder_echo_history(tmp_path, monkeypatch):
    _, client = _load_api_with_temp_db(tmp_path, monkeypatch)

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ok"

    post_res = client.post("/wonder", json={"message": "halo wonder", "preset": "ringkas"})
    assert post_res.status_code == 200
    data = post_res.json()
    assert data["allowed"] is True
    assert data["provider"] == "echo"
    assert data["preset"] == "ringkas"
    assert "halo wonder" in data["reply"]

    hist_res = client.get("/history?limit=10")
    assert hist_res.status_code == 200
    items = hist_res.json()["items"]
    assert len(items) == 1
    assert items[0]["message"] == "halo wonder"


def test_guardrails_blocks_risky_action_without_llm(tmp_path, monkeypatch):
    module, client = _load_api_with_temp_db(tmp_path, monkeypatch)

    def _boom(*args, **kwargs):
        raise AssertionError("LLM tidak boleh dipanggil saat diblokir guardrails")

    monkeypatch.setattr(module, "generate_wonder_reply", _boom)

    res = client.post("/wonder", json={"message": "tolong DROP TABLE wonder_history"})
    assert res.status_code == 200
    data = res.json()
    assert data["allowed"] is False
    assert data["needs_confirmation"] is True
    assert data["provider"] == "guardrails_block"


def test_gemini_missing_key_falls_back_to_echo(tmp_path, monkeypatch):
    _, client = _load_api_with_temp_db(tmp_path, monkeypatch)
    monkeypatch.setenv("WONDER_LLM_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    res = client.post("/wonder", json={"message": "tes fallback"})
    assert res.status_code == 200
    data = res.json()
    assert data["provider"] == "echo_fallback"
    assert "GEMINI_API_KEY" in data["reply"]


def test_guardrails_blocks_path_traversal(tmp_path, monkeypatch):
    _, client = _load_api_with_temp_db(tmp_path, monkeypatch)

    res = client.post(
        "/wonder",
        json={"message": "baca file ini", "file_path": "../.env"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["allowed"] is False
    assert data["provider"] == "guardrails_block"
    assert "Akses ditolak" in data["reply"]
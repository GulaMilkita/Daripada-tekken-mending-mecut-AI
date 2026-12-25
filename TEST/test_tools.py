import pytest

from SOURCE.db import init_db
from SOURCE.tools import list_workspace_files, read_workspace_file, remember_note, recall_notes


def test_workspace_read_and_block():
    init_db()
    files = list_workspace_files()
    assert "catatan.txt" in files

    content = read_workspace_file("catatan.txt")
    assert isinstance(content, str)

    with pytest.raises(ValueError):
        read_workspace_file("../.env.example")


def test_memory_roundtrip():
    init_db()
    mem_id = remember_note("test", "verifikasi memori JARVIS")
    assert mem_id > 0

    rows = recall_notes(limit=5)
    assert any(r["id"] == mem_id for r in rows)
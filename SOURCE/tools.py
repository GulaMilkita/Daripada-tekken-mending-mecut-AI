import time
import uuid
from pathlib import Path
from typing import Any

from SOURCE.config import MAX_READ_CHARS, WORKSPACE_DIR
from SOURCE.db import add_memory, list_memories, log_audit
from SOURCE.guardrails import resolve_safe_path, validate_readable_file


def list_workspace_files(workspace: Path = WORKSPACE_DIR) -> list[str]:
    trace_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()
    try:
        base = workspace.resolve()
        if not base.exists():
            files: list[str] = []
        else:
            files = sorted(
                str(p.relative_to(base)).replace("\\", "/")
                for p in base.rglob("*")
                if p.is_file()
            )
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "list_workspace_files", {"count": len(files)}, "ok", latency_ms)
        return files
    except Exception as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "list_workspace_files", {"error": str(exc)}, "error", latency_ms)
        raise


def read_workspace_file(
    rel_path: str,
    workspace: Path = WORKSPACE_DIR,
    max_chars: int = MAX_READ_CHARS,
) -> str:
    trace_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()
    args = {"rel_path": rel_path, "max_chars": max_chars}
    try:
        target = resolve_safe_path(workspace, rel_path)
        validate_readable_file(target)
        content = target.read_text(encoding="utf-8", errors="replace")[:max_chars]
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "read_workspace_file", args, "ok", latency_ms)
        return content
    except ValueError as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "read_workspace_file", {**args, "reason": str(exc)}, "blocked", latency_ms)
        raise
    except Exception as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "read_workspace_file", {**args, "error": str(exc)}, "error", latency_ms)
        raise


def search_workspace_notes(
    keyword: str,
    workspace: Path = WORKSPACE_DIR,
    max_hits: int = 10,
) -> list[dict[str, Any]]:
    trace_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()
    needle = keyword.strip().lower()
    hits: list[dict[str, Any]] = []
    try:
        for rel_path in list_workspace_files(workspace):
            target = resolve_safe_path(workspace, rel_path)
            try:
                validate_readable_file(target)
            except ValueError:
                continue
            lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
            for idx, line in enumerate(lines, start=1):
                if needle in line.lower():
                    hits.append({"file": rel_path, "line": idx, "text": line[:200]})
                    if len(hits) >= max_hits:
                        break
            if len(hits) >= max_hits:
                break
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "search_workspace_notes", {"keyword": keyword, "hits": len(hits)}, "ok", latency_ms)
        return hits
    except Exception as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "search_workspace_notes", {"keyword": keyword, "error": str(exc)}, "error", latency_ms)
        raise


def remember_note(category: str, content: str) -> int:
    trace_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()
    try:
        mem_id = add_memory(category, content)
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "remember_note", {"id": mem_id, "category": category}, "ok", latency_ms)
        return mem_id
    except Exception as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "remember_note", {"category": category, "error": str(exc)}, "error", latency_ms)
        raise


def recall_notes(limit: int = 10) -> list[dict[str, Any]]:
    trace_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()
    try:
        rows = list_memories(limit=limit)
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "recall_notes", {"limit": limit, "count": len(rows)}, "ok", latency_ms)
        return rows
    except Exception as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "recall_notes", {"error": str(exc)}, "error", latency_ms)
        raise
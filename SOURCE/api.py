import time
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from SOURCE.config import load_permissions, load_profiles, save_profiles
from SOURCE.db import add_memory, init_db, list_memories, log_audit
from SOURCE.tools import list_workspace_files, read_workspace_file, search_workspace_notes

app = FastAPI(title="WONDER Backend MVP")


class ProfileSwitch(BaseModel):
    name: str


class ChatRequest(BaseModel):
    message: str


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "assistant": "WONDER"}


@app.get("/config")
def get_config() -> dict:
    profiles = load_profiles()
    permissions = load_permissions()
    active = profiles.get("active", "kampus")
    return {
        "active_profile": active,
        "profile": profiles.get("profiles", {}).get(active, {}),
        "permissions": permissions,
    }


@app.post("/profile/active")
def set_active_profile(payload: ProfileSwitch) -> dict:
    start = time.perf_counter()
    trace_id = uuid.uuid4().hex[:12]
    profiles = load_profiles()
    available = profiles.get("profiles", {})
    if payload.name not in available:
        latency = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "profile.active", {"name": payload.name}, "error_404", latency)
        raise HTTPException(status_code=404, detail="Profil tidak ditemukan")

    profiles["active"] = payload.name
    save_profiles(profiles)
    latency = int((time.perf_counter() - start) * 1000)
    log_audit(trace_id, "profile.active", {"name": payload.name}, "ok", latency)
    return {"active_profile": payload.name}


@app.post("/chat")
def chat(payload: ChatRequest) -> dict:
    start = time.perf_counter()
    trace_id = uuid.uuid4().hex[:12]
    text = payload.message.strip()
    lower = text.lower()

    try:
        if lower == "files":
            reply = list_workspace_files()
            tool_name = "tools.files"
        elif lower.startswith("read "):
            target = text[5:].strip()
            reply = read_workspace_file(target)
            tool_name = "tools.read"
        elif lower.startswith("find "):
            kw = text[5:].strip()
            reply = search_workspace_notes(kw)
            tool_name = "tools.find"
        elif lower.startswith("note "):
            content = text[5:].strip()
            mem_id = add_memory("api", content)
            reply = f"Tersimpan (id={mem_id})."
            tool_name = "db.add_memory"
        elif lower == "notes":
            rows = list_memories(limit=10)
            reply = (
                "\n".join(f"[{r['id']}] ({r['category']}) {r['content']}" for r in rows)
                or "Belum ada catatan."
            )
            tool_name = "db.list_memories"
        else:
            reply = f"WONDER nerima: {text}"
            tool_name = "chat.echo"

        latency = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, tool_name, {"len": len(text)}, "ok", latency)
        return {"reply": reply}
    except Exception as exc:
        latency = int((time.perf_counter() - start) * 1000)
        log_audit(trace_id, "chat.error", {"error": str(exc)}, "error", latency)
        raise
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from SOURCE.config import load_permissions, load_profiles, save_profiles

from SOURCE.tools import list_workspace_files, read_workspace_file, search_workspace_notes
from SOURCE.db import add_memory, init_db, list_memories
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
    profiles = load_profiles()
    available = profiles.get("profiles", {})
    if payload.name not in available:
        raise HTTPException(status_code=404, detail="Profil tidak ditemukan")
    profiles["active"] = payload.name
    save_profiles(profiles)
    return {"active_profile": payload.name}


@app.post("/chat")
def chat(payload: ChatRequest) -> dict:
    text = payload.message.strip()
    lower = text.lower()

    if lower == "files":
        return {"reply": list_workspace_files()}
    if lower.startswith("read "):
        target = text[5:].strip()
        return {"reply": read_workspace_file(target)}
    if lower.startswith("find "):
        kw = text[5:].strip()
        return {"reply": search_workspace_notes(kw)}
    if lower.startswith("note "):
     content = text[5:].strip()
     mem_id = add_memory("api", content)
     return {"reply": f"Tersimpan (id={mem_id})."}
    if lower == "notes":
        rows = list_memories(limit=10)
        formatted = "\n".join(f"[{r['id']}] ({r['category']}) {r['content']}" for r in rows)
        return {"reply": formatted or "Belum ada catatan."}

    return {"reply": f"WONDER nerima: {text}"}
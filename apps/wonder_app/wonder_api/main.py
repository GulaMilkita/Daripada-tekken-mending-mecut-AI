from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="WONDER API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Dev lokal saja; batasi origin saat produksi
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class WonderRequest(BaseModel):
    message: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "wonder-fastapi"}


@app.post("/wonder")
def wonder(req: WonderRequest):
    # Ganti bagian ini dengan logika LLM / agent / SQLite WONDER aslinya
    return {
        "reply": f"WONDER menerima: {req.message}",
    }
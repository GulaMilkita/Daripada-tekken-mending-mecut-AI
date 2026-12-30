import os
import httpx
from .presets import get_system_prompt

class LLMAdapterError(RuntimeError):
    pass

def _call_echo(prompt: str, preset: str) -> str:
    return f"[WONDER/{preset} - echo] {prompt}"

def _call_ollama(prompt: str, system_prompt: str) -> str:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
    payload = {
        "model": model,
        "system": system_prompt,
        "prompt": prompt,
        "stream": False,
    }
    try:
        with httpx.Client(timeout=60.0) as client:
            res = client.post(f"{base_url}/api/generate", json=payload)
            res.raise_for_status()
            data = res.json()
            return (data.get("response") or "").strip() or "[WONDER] Respons kosong dari Ollama."
    except Exception as exc:
        raise LLMAdapterError(f"Ollama gagal dihubungi: {exc}") from exc

def _call_gemini(prompt: str, system_prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise LLMAdapterError("GEMINI_API_KEY belum diisi di .env.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": prompt}]}],
    }
    try:
        with httpx.Client(timeout=60.0) as client:
            res = client.post(url, params={"key": api_key}, json=payload)
            res.raise_for_status()
            data = res.json()
            candidates = data.get("candidates") or []
            parts = (((candidates[0] if candidates else {}).get("content") or {}).get("parts") or [])
            text = "".join(p.get("text", "") for p in parts).strip()
            return text or "[WONDER] Respons kosong dari Gemini."
    except Exception as exc:
        raise LLMAdapterError(f"Gemini gagal dihubungi: {exc}") from exc

def generate_wonder_reply(prompt: str, preset: str | None = None) -> tuple[str, str]:
    """Return (reply_text, provider_used) with safe fallback to echo."""
    provider = os.getenv("WONDER_LLM_PROVIDER", "echo").strip().lower()
    preset_name = (preset or os.getenv("WONDER_DEFAULT_PRESET", "default")).strip().lower()
    system_prompt = get_system_prompt(preset_name)

    if provider == "echo":
        return _call_echo(prompt, preset_name), "echo"

    try:
        if provider == "gemini":
            return _call_gemini(prompt, system_prompt), "gemini"
        if provider == "ollama":
            return _call_ollama(prompt, system_prompt), "ollama"
        return _call_echo(prompt, preset_name), "echo"
    except LLMAdapterError as err:
        # Fallback ramah pemula agar UI tidak langsung crash
        fallback = f"{_call_echo(prompt, preset_name)}\n\n(Catatan: {err})"
        return fallback, "echo_fallback"
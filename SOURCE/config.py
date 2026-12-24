from pathlib import Path
import os

# BASE_DIR mengarah ke folder SOK NGIDE (induk dari SOURCE)
BASE_DIR = Path(__file__).resolve().parent.parent

WORKSPACE_DIR = BASE_DIR / os.getenv("WORKSPACE_DIR", "WORKSPACE")
DATA_DIR = BASE_DIR / "DATA"
DB_PATH = BASE_DIR / os.getenv("DB_PATH", "DATA/jarvis.db")
MAX_READ_CHARS = 4000
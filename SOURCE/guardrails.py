from pathlib import Path

ALLOWED_EXTENSIONS = {".txt", ".md", ".py", ".cpp", ".h", ".json", ".csv"}

def resolve_safe_path(base_dir: Path, relative_path: str) -> Path:
    base = base_dir.resolve()
    target = (base / relative_path).resolve()

    if target != base and base not in target.parents:
        raise ValueError(f"Akses ditolak: path di luar {base.name}")

    return target

def validate_readable_file(path: Path) -> None:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {path.name}")

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Ekstensi file tidak diizinkan: {path.suffix}")
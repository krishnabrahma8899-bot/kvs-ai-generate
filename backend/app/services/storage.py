"""Local storage folder dhoondho (S3 baad mein plug-in hoga)."""
import pathlib
from app.core.config import get_settings


def storage_dir() -> pathlib.Path:
    raw = pathlib.Path(get_settings().local_storage_dir)
    candidates = [raw, pathlib.Path("..") / "storage", pathlib.Path("storage")]
    for c in candidates:
        if c.exists():
            return c.resolve()
    raw.mkdir(parents=True, exist_ok=True)
    return raw.resolve()


def clips_dir() -> pathlib.Path:
    d = storage_dir() / "clips"
    d.mkdir(parents=True, exist_ok=True)
    return d

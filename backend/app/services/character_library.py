"""Character library: ek baar character banao, har film mein wahi chehra.
storage/characters.json mein save rehta hai."""
import json
import threading

from app.services.storage import storage_dir

_lock = threading.Lock()


def _file():
    return storage_dir() / "characters.json"


def _load() -> dict:
    f = _file()
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return {}


def list_characters() -> list[dict]:
    with _lock:
        return sorted(_load().values(), key=lambda c: c["name"].lower())


def save_character(character: dict) -> dict:
    with _lock:
        data = _load()
        data[character["name"].lower()] = character
        _file().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return character


def delete_character(name: str) -> bool:
    with _lock:
        data = _load()
        if name.lower() not in data:
            return False
        del data[name.lower()]
        _file().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return True

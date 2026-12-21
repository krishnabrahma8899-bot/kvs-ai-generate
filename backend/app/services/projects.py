"""Projects save/resume.
Abhi JSON file mein save hote hain (storage/projects.json) taaki bina
database ke bhi kaam kare. PostgreSQL table ka model taiyaar hai
(app/models/project.py); production mein wahi chalega."""
import json
import threading
import uuid
from datetime import datetime, timezone

from app.services.storage import storage_dir

_lock = threading.Lock()


def _file():
    return storage_dir() / "projects.json"


def _load() -> dict:
    f = _file()
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_all(projects: dict) -> None:
    _file().write_text(json.dumps(projects, ensure_ascii=False, indent=2), encoding="utf-8")


def list_projects(owner: str = 'admin') -> list[dict]:
    with _lock:
        projects = _load()
    return sorted(
        ({"id": p["id"], "name": p["name"], "updated_at": p["updated_at"],
          "scene_count": len(p.get("data", {}).get("scenes", []))}
         for p in projects.values() if p.get('owner','admin') == owner),
        key=lambda p: p["updated_at"], reverse=True)


def create_project(name: str, data: dict, owner: str = 'admin') -> dict:
    project = {"id": uuid.uuid4().hex[:12], "name": name, "data": data, "owner": owner,
               "updated_at": datetime.now(timezone.utc).isoformat()}
    with _lock:
        projects = _load()
        projects[project["id"]] = project
        _save_all(projects)
    return project


def get_project(project_id: str) -> dict | None:
    with _lock:
        return _load().get(project_id)


def update_project(project_id: str, name: str, data: dict) -> dict | None:
    with _lock:
        projects = _load()
        if project_id not in projects:
            return None
        projects[project_id].update(
            name=name, data=data,
            updated_at=datetime.now(timezone.utc).isoformat())
        _save_all(projects)
        return projects[project_id]


def delete_project(project_id: str) -> bool:
    with _lock:
        projects = _load()
        if project_id not in projects:
            return False
        del projects[project_id]
        _save_all(projects)
        return True


def duplicate_project(project_id: str) -> dict | None:
    import copy
    with _lock:
        projects = _load()
        original = projects.get(project_id)
        if original is None:
            return None
        clone = copy.deepcopy(original)
        clone["id"] = uuid.uuid4().hex[:12]
        clone["name"] = original["name"] + " (copy)"
        clone["updated_at"] = datetime.now(timezone.utc).isoformat()
        projects[clone["id"]] = clone
        _save_all(projects)
        return clone

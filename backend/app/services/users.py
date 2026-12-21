"""User accounts: email signup/login, hashed passwords, sessions.
Stored in storage/users.json (PostgreSQL in production). Passwords are
PBKDF2-HMAC-SHA256 hashed with a per-user salt - never stored in plain text."""
import hashlib, hmac, json, secrets, threading, time, uuid
from datetime import datetime, timezone
from app.services.storage import storage_dir

_lock = threading.Lock()
_attempts: dict[str, list[float]] = {}

def _file(): return storage_dir() / "users.json"
def _load() -> dict:
    f = _file()
    if not f.exists(): return {}
    try: return json.loads(f.read_text(encoding="utf-8"))
    except Exception: return {}
def _save(users: dict) -> None:
    _file().write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")

def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()

def rate_limited(key: str, limit: int = 10, window: int = 600) -> bool:
    now = time.time()
    hits = [t for t in _attempts.get(key, []) if now - t < window]
    hits.append(now); _attempts[key] = hits
    return len(hits) > limit

def _public(u: dict) -> dict:
    return {"id": u["id"], "name": u["name"], "email": u["email"],
            "verified": u["verified"], "plan": u.get("plan", "free"),
            "plan_expires": u.get("plan_expires"), "credits": u.get("credits", 0),
            "created_at": u["created_at"]}

def signup(name: str, email: str, password: str) -> tuple[dict, str]:
    email = email.strip().lower()
    with _lock:
        users = _load()
        if any(u["email"] == email for u in users.values()):
            raise ValueError("An account with this email already exists. Please sign in.")
        salt = secrets.token_hex(16)
        user = {"id": uuid.uuid4().hex[:16], "name": name.strip() or email.split("@")[0],
                "email": email, "salt": salt, "password_hash": _hash(password, salt),
                "verified": False, "verify_token": secrets.token_urlsafe(24),
                "reset_token": None, "sessions": [], "plan": "free",
                "plan_expires": None, "credits": 20, "banned": False,
                "created_at": datetime.now(timezone.utc).isoformat()}
        users[user["id"]] = user; _save(users)
        return _public(user), user["verify_token"]

def _new_session(users: dict, user: dict) -> str:
    token = secrets.token_urlsafe(32)
    user["sessions"] = (user.get("sessions", []) + [token])[-5:]
    users[user["id"]] = user; _save(users)
    return token

def login(email: str, password: str) -> tuple[dict, str]:
    email = email.strip().lower()
    with _lock:
        users = _load()
        user = next((u for u in users.values() if u["email"] == email), None)
        if not user or not user.get("password_hash") or not hmac.compare_digest(
                _hash(password, user["salt"]), user["password_hash"]):
            raise ValueError("Incorrect email or password.")
        if user.get("banned"):
            raise ValueError("This account has been suspended. Please contact support.")
        return _public(user), _new_session(users, user)

def google_login(email: str, name: str) -> tuple[dict, str]:
    email = email.strip().lower()
    with _lock:
        users = _load()
        user = next((u for u in users.values() if u["email"] == email), None)
        if not user:
            user = {"id": uuid.uuid4().hex[:16], "name": name or email.split("@")[0],
                    "email": email, "salt": "", "password_hash": "", "verified": True,
                    "verify_token": None, "reset_token": None, "sessions": [],
                    "plan": "free", "plan_expires": None, "credits": 0, "banned": False,
                    "created_at": datetime.now(timezone.utc).isoformat()}
            users[user["id"]] = user
        user["verified"] = True
        return _public(user), _new_session(users, user)

def user_for_token(token: str) -> dict | None:
    if not token: return None
    with _lock:
        for u in _load().values():
            if token in u.get("sessions", []):
                return _public(u)
    return None

def verify_email(token: str) -> bool:
    with _lock:
        users = _load()
        for u in users.values():
            if u.get("verify_token") and hmac.compare_digest(u["verify_token"], token):
                u["verified"] = True; u["verify_token"] = None; _save(users); return True
    return False

def forgot(email: str) -> str | None:
    email = email.strip().lower()
    with _lock:
        users = _load()
        for u in users.values():
            if u["email"] == email:
                u["reset_token"] = secrets.token_urlsafe(24); _save(users)
                return u["reset_token"]
    return None

def reset_password(token: str, password: str) -> bool:
    with _lock:
        users = _load()
        for u in users.values():
            if u.get("reset_token") and hmac.compare_digest(u["reset_token"], token):
                u["salt"] = secrets.token_hex(16)
                u["password_hash"] = _hash(password, u["salt"])
                u["reset_token"] = None; u["sessions"] = []; _save(users); return True
    return False

def logout_all(user_id: str) -> None:
    with _lock:
        users = _load()
        if user_id in users:
            users[user_id]["sessions"] = []; _save(users)

def all_users() -> list[dict]:
    with _lock: return [_public(u) for u in _load().values()]

def update_user(user_id: str, **fields) -> dict | None:
    with _lock:
        users = _load()
        if user_id not in users: return None
        users[user_id].update(fields); _save(users)
        return _public(users[user_id])

def delete_user(user_id: str) -> bool:
    with _lock:
        users = _load()
        if user_id not in users: return False
        del users[user_id]; _save(users); return True

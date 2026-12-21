"""Roz ka kharcha cap: paid API par paisa behne se roko.
Har din ka estimated kharcha storage/spend.json mein likha jata hai."""
import json
import threading
from datetime import date

from app.core.config import get_settings
from app.services.storage import storage_dir

_lock = threading.Lock()


def _file():
    return storage_dir() / "spend.json"


def _load() -> dict:
    f = _file()
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return {}


def today_spend() -> float:
    with _lock:
        return float(_load().get(date.today().isoformat(), 0.0))


def cap_usd() -> float:
    return get_settings().daily_spend_cap_usd


def check_cap(projected_usd: float) -> str:
    """Khali string = theek hai. Warna saaf error message."""
    if projected_usd <= 0:
        return ""
    spent = today_spend()
    if spent + projected_usd > cap_usd():
        return (f"Aaj ka kharcha cap pura ho gaya hai: aaj ${spent:.2f} kharch, "
                f"cap ${cap_usd():.2f}, is kaam ka estimate ${projected_usd:.2f}. "
                "Cap badhana ho to .env mein DAILY_SPEND_CAP_USD badlo.")
    return ""


def record_spend(amount_usd: float) -> None:
    if amount_usd <= 0:
        return
    with _lock:
        data = _load()
        key = date.today().isoformat()
        data[key] = round(float(data.get(key, 0.0)) + amount_usd, 4)
        _file().write_text(json.dumps(data, indent=2), encoding="utf-8")

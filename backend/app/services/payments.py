"""Razorpay payments (TEST mode until keys go live).
Plans are prepaid, never auto-renew. Card details are never stored -
Razorpay handles them. Payments activate only after signature checks."""
import hashlib, hmac, json, threading, uuid
from datetime import datetime, timedelta, timezone
from app.services.storage import storage_dir
from app.services import users as user_service

PLANS = {
    "monthly":   {"name": "Monthly",     "price_inr": 199, "days": 30,  "credits": 300},
    "halfyearly":{"name": "Half-Yearly", "price_inr": 599, "days": 180, "credits": 300},
    "yearly":    {"name": "Yearly",      "price_inr": 999, "days": 365, "credits": 300},
}
_lock = threading.Lock()
def _file(): return storage_dir() / "payments.json"
def _load() -> list:
    f = _file()
    if not f.exists(): return []
    try: return json.loads(f.read_text(encoding="utf-8"))
    except Exception: return []
def _save(rows: list) -> None:
    _file().write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

def create_order(user_id: str, plan_key: str) -> dict:
    plan = PLANS[plan_key]
    order = {"id": "order_" + uuid.uuid4().hex[:14], "user_id": user_id,
             "plan": plan_key, "amount_inr": plan["price_inr"],
             "amount_paise": plan["price_inr"] * 100, "currency": "INR",
             "status": "created", "payment_id": None,
             "created_at": datetime.now(timezone.utc).isoformat(),
             "invoice_no": None}
    with _lock:
        rows = _load(); rows.append(order); _save(rows)
    return order

def _activate(order: dict, payment_id: str) -> dict:
    plan = PLANS[order["plan"]]
    now = datetime.now(timezone.utc)
    user = next((u for u in user_service.all_users() if u["id"] == order["user_id"]), None)
    base = now
    if user and user.get("plan_expires"):
        try:
            exp = datetime.fromisoformat(user["plan_expires"])
            if exp > now: base = exp
        except Exception: pass
    expires = base + timedelta(days=plan["days"])
    user_service.update_user(order["user_id"], plan=order["plan"],
                             plan_expires=expires.isoformat(),
                             credits=(user.get("credits", 0) if user else 0) + plan["credits"])
    order["status"] = "paid"; order["payment_id"] = payment_id
    order["paid_at"] = now.isoformat()
    order["invoice_no"] = "KVS-" + now.strftime("%Y%m") + "-" + order["id"][-6:].upper()
    return order

def mark_paid(order_id: str, payment_id: str) -> dict | None:
    with _lock:
        rows = _load()
        for o in rows:
            if o["id"] == order_id:
                if o["status"] != "paid":
                    _activate(o, payment_id)
                _save(rows); return o
    return None

def history(user_id: str) -> list:
    return [o for o in reversed(_load()) if o["user_id"] == user_id]

def all_payments() -> list:
    return list(reversed(_load()))

def verify_checkout_signature(order_id: str, payment_id: str, signature: str, secret: str) -> bool:
    expected = hmac.new(secret.encode(), f"{order_id}|{payment_id}".encode(),
                        hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature or "")

def verify_webhook_signature(body: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature or "")

def plan_active(user: dict | None) -> bool:
    if not user or user.get("plan") in (None, "free"): return False
    exp = user.get("plan_expires")
    if not exp: return False
    try: return datetime.fromisoformat(exp) > datetime.now(timezone.utc)
    except Exception: return False

def days_left(user: dict | None) -> int:
    if not plan_active(user): return 0
    return max(0, (datetime.fromisoformat(user["plan_expires"]) - datetime.now(timezone.utc)).days)

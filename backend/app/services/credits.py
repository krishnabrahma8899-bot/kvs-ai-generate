"""Usage credits: har clip credits khata hai, taaki video API ka kharcha
plan ke andar rahe. Limits admin config file mein hain: config/limits.json"""
import json, pathlib
from app.services import users as user_service

def limits() -> dict:
    for p in [pathlib.Path("config/limits.json"),
              pathlib.Path(__file__).resolve().parents[2] / "config" / "limits.json"]:
        if p.exists():
            try: return json.loads(p.read_text(encoding="utf-8"))
            except Exception: pass
    return {"credits_per_clip": 10, "monthly_credits": {"free": 20}}

def cost_for_clips(clips: int) -> int:
    return clips * int(limits().get("credits_per_clip", 10))

def balance(user: dict) -> int:
    return int(user.get("credits", 0))

def deduct(user_id: str, amount: int) -> int | None:
    user = next((u for u in user_service.all_users() if u["id"] == user_id), None)
    if not user or balance(user) < amount:
        return None
    new = balance(user) - amount
    user_service.update_user(user_id, credits=new)
    return new

def grant(user_id: str, amount: int) -> int | None:
    user = next((u for u in user_service.all_users() if u["id"] == user_id), None)
    if not user: return None
    new = balance(user) + amount
    user_service.update_user(user_id, credits=new)
    return new

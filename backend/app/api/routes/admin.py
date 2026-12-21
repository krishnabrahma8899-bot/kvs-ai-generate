"""Admin dashboard - sirf owner (APP_PASSWORD token) ke liye."""
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from app.api.routes.auth import valid_token
from app.services import credits, payments, spend, users as user_service

router = APIRouter(prefix="/api/admin", tags=["admin"])

def _admin(request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    if not valid_token(token) or user_service.user_for_token(token):
        raise HTTPException(403, "Admin access only.")

@router.get("/stats")
def stats(request: Request):
    _admin(request)
    users = user_service.all_users()
    pays = payments.all_payments()
    paid = [p for p in pays if p["status"] == "paid"]
    return {"total_users": len(users),
            "active_subscriptions": sum(1 for u in users if payments.plan_active(u)),
            "revenue_inr": sum(p["amount_inr"] for p in paid),
            "payments": len(paid),
            "generation_cost_today_usd": spend.today_spend(),
            "daily_cap_usd": spend.cap_usd(),
            "failed_jobs": 0,
            "users": users}

class AdminAction(BaseModel):
    user_id: str
    credits: int = 0
    extend_days: int = 0
    banned: bool | None = None

@router.post("/user")
def user_action(req: AdminAction, request: Request):
    _admin(request)
    user = next((u for u in user_service.all_users() if u["id"] == req.user_id), None)
    if not user:
        raise HTTPException(404, "User not found.")
    fields = {}
    if req.credits:
        fields["credits"] = max(0, user.get("credits", 0) + req.credits)
    if req.extend_days:
        base = datetime.now(timezone.utc)
        if user.get("plan_expires"):
            try: base = max(base, datetime.fromisoformat(user["plan_expires"]))
            except Exception: pass
        fields["plan_expires"] = (base + timedelta(days=req.extend_days)).isoformat()
        if user.get("plan") in (None, "free"):
            fields["plan"] = "monthly"
    if req.banned is not None:
        fields["banned"] = req.banned
        if req.banned:
            user_service.logout_all(req.user_id)
    updated = user_service.update_user(req.user_id, **fields)
    return {"user": updated, "message": "User updated."}

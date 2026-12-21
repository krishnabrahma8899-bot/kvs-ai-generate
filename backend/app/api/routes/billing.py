"""Billing API: plans, Razorpay orders, webhook, invoices."""
import base64, json, urllib.request
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from app.core.config import get_settings
from app.services import payments, credits, users as user_service

router = APIRouter(prefix="/api/billing", tags=["billing"])

def _user(request: Request) -> dict:
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in to continue.")
    return user

@router.get("/plans")
def plans():
    return {"plans": payments.PLANS, "test_mode": not get_settings().razorpay_key_id.startswith("rzp_live")}

class OrderRequest(BaseModel):
    plan: str

@router.post("/order")
def order(req: OrderRequest, request: Request):
    user = _user(request)
    if req.plan not in payments.PLANS:
        raise HTTPException(400, "Unknown plan.")
    settings = get_settings()
    local = payments.create_order(user["id"], req.plan)
    if settings.razorpay_key_id and settings.razorpay_key_secret:
        # Asli Razorpay order (test keys = test mode)
        body = json.dumps({"amount": local["amount_paise"], "currency": "INR",
                           "receipt": local["id"]}).encode()
        auth = base64.b64encode(f"{settings.razorpay_key_id}:{settings.razorpay_key_secret}".encode()).decode()
        req2 = urllib.request.Request("https://api.razorpay.com/v1/orders", data=body,
            headers={"Authorization": "Basic " + auth, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req2, timeout=15) as r:
                rzp = json.load(r)
            local["razorpay_order_id"] = rzp["id"]
        except Exception:
            raise HTTPException(502, "Payment service is unavailable. Please try again.")
    return {"order": local, "key_id": settings.razorpay_key_id,
            "test_mode": not settings.razorpay_key_id.startswith("rzp_live")}

class VerifyRequest(BaseModel):
    order_id: str
    payment_id: str = ""
    signature: str = ""

@router.post("/verify")
def verify(req: VerifyRequest, request: Request):
    _user(request)
    settings = get_settings()
    if settings.razorpay_key_secret:
        if not payments.verify_checkout_signature(req.order_id, req.payment_id,
                                                  req.signature, settings.razorpay_key_secret):
            raise HTTPException(400, "Payment verification failed.")
    elif settings.razorpay_key_id:
        raise HTTPException(400, "Payment verification failed.")
    # Bina keys ke: TEST mode mock payment (koi paisa nahi)
    paid = payments.mark_paid(req.order_id, req.payment_id or "pay_test_" + req.order_id[-8:])
    if not paid:
        raise HTTPException(404, "Order not found.")
    return {"order": paid, "message": "Payment successful. Your plan is active."}

@router.post("/webhook")
async def webhook(request: Request):
    body = await request.body()
    secret = get_settings().razorpay_webhook_secret
    if secret and not payments.verify_webhook_signature(
            body, request.headers.get("x-razorpay-signature", ""), secret):
        raise HTTPException(400, "Invalid webhook signature.")
    try:
        event = json.loads(body or b"{}")
    except Exception:
        raise HTTPException(400, "Invalid payload.")
    if event.get("event") == "payment.captured":
        entity = event.get("payload", {}).get("payment", {}).get("entity", {})
        receipt = entity.get("notes", {}).get("receipt") or entity.get("order_id", "")
        payments.mark_paid(receipt, entity.get("id", ""))
    return {"received": True}

@router.get("/me")
def my_billing(request: Request):
    user = _user(request)
    return {"plan": user.get("plan", "free"), "active": payments.plan_active(user),
            "days_left": payments.days_left(user), "expires": user.get("plan_expires"),
            "credits": user.get("credits", 0), "history": payments.history(user["id"])}


@router.get("/credits")
def credit_info(request: Request):
    user = _user(request)
    cfg = credits.limits()
    return {"balance": credits.balance(user), "credits_per_clip": cfg.get("credits_per_clip", 10),
            "monthly_credits": cfg.get("monthly_credits", {}), "packs": cfg.get("credit_packs", [])}

@router.get("/credits/estimate")
def credit_estimate(clips: int, request: Request):
    user = _user(request)
    cost = credits.cost_for_clips(max(1, clips))
    return {"clips": clips, "credits_needed": cost, "balance": credits.balance(user),
            "enough": credits.balance(user) >= cost,
            "message": f"This video will use {cost} credits."}

class PackRequest(BaseModel):
    pack: str

@router.post("/credits/buy")
def buy_credits(req: PackRequest, request: Request):
    user = _user(request)
    pack = next((p for p in credits.limits().get("credit_packs", []) if p["key"] == req.pack), None)
    if not pack:
        raise HTTPException(400, "Unknown credit pack.")
    # TEST mode: Razorpay keys lagne par yahi order checkout se jayega
    new_balance = credits.grant(user["id"], int(pack["credits"]))
    return {"message": f"Test purchase successful. {pack['credits']} credits added.",
            "balance": new_balance, "price_inr": pack["price_inr"], "test_mode": True}

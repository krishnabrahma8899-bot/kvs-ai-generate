"""Password login: sirf malik app khol sake.
Password .env mein APP_PASSWORD. Khali ho to login band (sirf local test)."""
import hashlib
import hmac

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.config import get_settings
from app.services import spend

router = APIRouter(prefix="/api", tags=["auth"])


def make_token(password: str) -> str:
    return hmac.new(password.encode(), b"ai-video-studio-login", hashlib.sha256).hexdigest()


def valid_token(token: str) -> bool:
    password = get_settings().app_password
    if not password:
        return True
    return hmac.compare_digest(token or "", make_token(password))


class LoginRequest(BaseModel):
    password: str


@router.post("/auth/login")
def login(req: LoginRequest):
    password = get_settings().app_password
    if not password:
        return {"token": "", "login_required": False}
    if not hmac.compare_digest(req.password, password):
        raise HTTPException(401, "Password galat hai. Dobara try karo.")
    return {"token": make_token(password), "login_required": True}


@router.get("/auth/status")
def status():
    return {"login_required": bool(get_settings().app_password)}


@router.get("/spend")
def spend_status():
    return {"today_usd": spend.today_spend(), "cap_usd": spend.cap_usd()}

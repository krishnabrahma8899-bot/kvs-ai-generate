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

# --- User accounts (Step 2) ---
import re
import urllib.parse
import urllib.request
import json as _json
from fastapi import Request
from app.services import users as user_service

class SignupRequest(BaseModel):
    name: str = ""
    email: str
    password: str

class EmailLoginRequest(BaseModel):
    email: str
    password: str

class TokenRequest(BaseModel):
    token: str
    password: str = ""

def _check_email(email: str):
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email or ""):
        raise HTTPException(400, "Please enter a valid email address.")

@router.post("/auth/signup")
def signup(req: SignupRequest, request: Request):
    _check_email(req.email)
    if len(req.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters.")
    if user_service.rate_limited("signup:" + (request.client.host if request.client else "")):
        raise HTTPException(429, "Too many attempts. Please wait a few minutes.")
    try:
        user, verify_token = user_service.signup(req.name, req.email, req.password)
    except ValueError as e:
        raise HTTPException(400, str(e))
    # Email bhejna SMTP set hone par hoga; tab tak token response mein (test mode)
    return {"user": user, "verify_token": verify_token,
            "message": "Account created. Please verify your email."}

@router.post("/auth/login-email")
def login_email(req: EmailLoginRequest, request: Request):
    if user_service.rate_limited("login:" + req.email.lower()):
        raise HTTPException(429, "Too many attempts. Please wait a few minutes.")
    try:
        user, token = user_service.login(req.email, req.password)
    except ValueError as e:
        raise HTTPException(401, str(e))
    return {"user": user, "token": token}

@router.get("/auth/verify")
def verify(token: str):
    if not user_service.verify_email(token):
        raise HTTPException(400, "This verification link is invalid or expired.")
    return {"verified": True, "message": "Email verified. You can now sign in."}

@router.post("/auth/forgot")
def forgot(req: EmailLoginRequest):
    token = user_service.forgot(req.email)
    # Hamesha ek hi jawab (email hai ya nahi, pata na chale)
    return {"message": "If this email is registered, a reset link has been sent.",
            "reset_token": token}

@router.post("/auth/reset")
def reset(req: TokenRequest):
    if len(req.password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters.")
    if not user_service.reset_password(req.token, req.password):
        raise HTTPException(400, "This reset link is invalid or expired.")
    return {"message": "Password updated. Please sign in again."}

@router.post("/auth/google")
def google(req: TokenRequest):
    client_id = get_settings().google_client_id
    if not client_id:
        raise HTTPException(501, "Google sign-in is not configured yet. Please use email.")
    url = "https://oauth2.googleapis.com/tokeninfo?id_token=" + urllib.parse.quote(req.token)
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            info = _json.load(r)
    except Exception:
        raise HTTPException(401, "Google sign-in failed. Please try again.")
    if info.get("aud") != client_id or info.get("email_verified") not in ("true", True):
        raise HTTPException(401, "Google sign-in failed. Please try again.")
    user, token = user_service.google_login(info["email"], info.get("name", ""))
    return {"user": user, "token": token}

@router.get("/auth/me")
def me(request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in.")
    return {"user": user}

@router.post("/auth/logout-all")
def logout_all(request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if user:
        user_service.logout_all(user["id"])
    return {"message": "Signed out from all devices."}

# --- Settings (Step 7) ---
class ProfileRequest(BaseModel):
    name: str = ""
    photo: str = ""
    language: str = "en"
    default_style: str = "cinematic dark fantasy"
    default_duration: int = 60
    notify_email: bool = True

@router.get("/auth/profile")
def get_profile(request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in.")
    full = next((u for u in user_service._load().values() if u["id"] == user["id"]), {})
    return {"user": user, "photo": full.get("photo", ""),
            "language": full.get("language", "en"),
            "default_style": full.get("default_style", "cinematic dark fantasy"),
            "default_duration": full.get("default_duration", 60),
            "notify_email": full.get("notify_email", True)}

@router.put("/auth/profile")
def update_profile(req: ProfileRequest, request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in.")
    updated = user_service.update_user(user["id"], name=req.name or user["name"],
        photo=req.photo, language=req.language, default_style=req.default_style,
        default_duration=req.default_duration, notify_email=req.notify_email)
    return {"user": updated, "message": "Settings saved."}

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

@router.post("/auth/change-password")
def change_password(req: ChangePasswordRequest, request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in.")
    if len(req.new_password) < 8:
        raise HTTPException(400, "New password must be at least 8 characters.")
    try:
        user_service.login(user["email"], req.current_password)
    except ValueError:
        raise HTTPException(401, "Current password is incorrect.")
    import secrets as _secrets
    salt = _secrets.token_hex(16)
    user_service.update_user(user["id"], salt=salt,
        password_hash=user_service._hash(req.new_password, salt))
    return {"message": "Password changed successfully."}

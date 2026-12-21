"""AI Video Studio backend ka main darwaza (FastAPI)."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.health import router as health_router
from app.api.routes.scripts import router as scripts_router
from app.api.routes.video import router as video_router
from app.api.routes.auth import router as auth_router, valid_token
from app.services import users as _users
from app.api.routes.characters import router as characters_router
from app.api.routes.lipsync import router as lipsync_router
from app.api.routes.projects import router as projects_router
from app.api.routes.music import router as music_router
from app.api.routes.pipeline import router as pipeline_router
from app.api.routes.sfx import router as sfx_router
from app.api.routes.billing import router as billing_router
from app.api.routes.research import router as research_router
from app.api.routes.privacy import router as privacy_router
from app.api.routes.admin import router as admin_router
from app.api.routes.voice import router as voice_router
from fastapi.staticfiles import StaticFiles
from app.services.storage import storage_dir
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(title="AI Video Studio API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.backend_cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router)
app.include_router(scripts_router)
app.include_router(video_router)
app.include_router(voice_router)
app.include_router(music_router)
app.include_router(pipeline_router)
app.include_router(characters_router)
app.include_router(auth_router)
app.include_router(lipsync_router)
app.include_router(projects_router)
app.include_router(sfx_router)
app.include_router(billing_router)
app.include_router(research_router)
app.include_router(privacy_router)
app.include_router(admin_router)
app.mount('/media', StaticFiles(directory=str(storage_dir())), name='media')


@app.middleware("http")
async def require_login(request, call_next):
    # Login aur health khule hain; baaki API ke liye token chahiye
    if request.url.path.startswith("/api/") and not request.url.path.startswith("/api/auth/") and request.url.path not in ("/api/billing/webhook", "/api/billing/plans"):
        token = request.headers.get("authorization", "").removeprefix("Bearer ").strip() or request.query_params.get("token", "")
        if not valid_token(token) and not _users.user_for_token(token):
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=401,
                                content={"detail": "Login chahiye. Pehle password se login karo."})
    return await call_next(request)


@app.get("/")
def root():
    return {"app": settings.app_name, "status": "ok", "docs": "/docs"}

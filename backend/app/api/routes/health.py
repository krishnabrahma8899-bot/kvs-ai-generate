"""Health check: backend, database aur Redis zinda hain ya nahi."""
import redis
from fastapi import APIRouter
from app.core.config import get_settings
from app.db.session import check_database

router = APIRouter(tags=["health"])


def check_redis() -> str:
    try:
        client = redis.Redis.from_url(get_settings().redis_url, socket_connect_timeout=2)
        return "ok" if client.ping() else "down"
    except Exception:
        return "down"


@router.get("/health")
def health():
    return {
        "status": "ok",
        "app": get_settings().app_name,
        "database": check_database(),
        "redis": check_redis(),
    }

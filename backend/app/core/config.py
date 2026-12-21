"""App settings. Saari values .env se aati hain, code mein koi key nahi."""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")

    app_env: str = "development"
    app_name: str = "ai-video-studio"
    backend_cors_origins: str = "http://localhost:3000"
    database_url: str = "postgresql+psycopg://studio:studio@localhost:5432/ai_video_studio"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"
    storage_backend: str = "local"
    local_storage_dir: str = "./storage"
    script_provider: str = "claude"
    anthropic_api_key: str = ""
    claude_model: str = ""
    video_provider: str = "mock"
    veo_api_key: str = ""
    kling_api_key: str = ""
    runway_api_key: str = ""
    luma_api_key: str = ""
    voice_provider: str = "elevenlabs"
    elevenlabs_api_key: str = ""
    elevenlabs_voice_id_hindi: str = ""
    elevenlabs_voice_id_english: str = ""
    lipsync_provider: str = ""
    lipsync_api_key: str = ""
    lipsync_public_base_url: str = ""
    app_password: str = ""
    google_client_id: str = ""
    smtp_host: str = ""
    smtp_user: str = ""
    smtp_password: str = ""
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    daily_spend_cap_usd: float = 5.0


@lru_cache
def get_settings() -> Settings:
    return Settings()

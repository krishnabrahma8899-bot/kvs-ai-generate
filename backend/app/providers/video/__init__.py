"""Video provider chuno. Key na ho to mock chalega (free test clip)."""
from app.core.config import get_settings
from app.providers.video.base import RATES_USD_PER_SECOND, VideoProvider
from app.providers.video.mock import MockVideoProvider
from app.providers.video.remote import PendingVideoProvider, RunwayVideoProvider

KEY_FIELDS = {"kling": "kling_api_key", "veo": "veo_api_key",
              "runway": "runway_api_key", "luma": "luma_api_key"}


def get_video_provider(requested: str) -> tuple[VideoProvider, str]:
    """(provider, note) lautata hai. Note tab jab manga gaya provider na chal paya."""
    settings = get_settings()
    name = (requested or settings.video_provider or "mock").lower()
    if name == "mock":
        return MockVideoProvider(), ""
    key = getattr(settings, KEY_FIELDS.get(name, ""), "")
    if not key:
        return MockVideoProvider(), f"{name} ki API key .env mein nahi hai, isliye free mock test clip bana hai."
    if name == "runway":
        return RunwayVideoProvider(key), ""
    return PendingVideoProvider(name, key), ""

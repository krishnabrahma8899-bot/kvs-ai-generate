"""Lip sync provider chuno.
Key + public link ho to asli API, warna test mode (samay par captions)."""
from app.core.config import get_settings
from app.providers.lipsync.base import LipSyncProvider
from app.providers.lipsync.mock import MockLipSyncProvider
from app.providers.lipsync.sync_api import SyncApiLipSyncProvider
from app.services.storage import storage_dir


def get_lipsync_provider() -> tuple[LipSyncProvider, str]:
    settings = get_settings()
    if settings.lipsync_api_key and settings.lipsync_public_base_url:
        return SyncApiLipSyncProvider(
            settings.lipsync_api_key, settings.lipsync_public_base_url, storage_dir()), ""
    if settings.lipsync_api_key:
        return MockLipSyncProvider(), (
            "Lip sync key hai, lekin LIPSYNC_PUBLIC_BASE_URL .env mein nahi hai, "
            "isliye test mode laga hai.")
    return MockLipSyncProvider(), (
        "Test mode: dialogue shabd-shabd samay par captions mein chalega. "
        "Asli honth hilane ke liye LIPSYNC_API_KEY lagegi.")

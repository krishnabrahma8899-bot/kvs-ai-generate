"""SFX provider chuno. Abhi mock; asli library baad mein plug-in hogi."""
from app.providers.sfx.base import SfxProvider
from app.providers.sfx.mock import MockSfxProvider, suggest_sfx

__all__ = ["get_sfx_provider", "suggest_sfx"]


def get_sfx_provider() -> tuple[SfxProvider, str]:
    return MockSfxProvider(), "Abhi test SFX hai. Asli sound library baad mein plug-in hogi."

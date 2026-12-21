"""Music provider chuno. Abhi mock; asli API yahin plug-in hogi."""
from app.providers.music.base import MusicProvider
from app.providers.music.mock import MockMusicProvider


def get_music_provider() -> tuple[MusicProvider, str]:
    return MockMusicProvider(), "Abhi test music hai (ambient pad). Asli music API baad mein plug-in hogi."

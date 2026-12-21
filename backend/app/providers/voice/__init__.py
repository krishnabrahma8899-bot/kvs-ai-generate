"""Voice provider chuno. Key na ho to mock test awaaz."""
from app.core.config import get_settings
from app.providers.voice.base import VoiceProvider
from app.providers.voice.elevenlabs import ElevenLabsVoiceProvider
from app.providers.voice.mock import MockVoiceProvider


def get_voice_provider() -> tuple[VoiceProvider, str]:
    settings = get_settings()
    if settings.voice_provider == "elevenlabs" and settings.elevenlabs_api_key:
        return ElevenLabsVoiceProvider(
            settings.elevenlabs_api_key,
            settings.elevenlabs_voice_id_hindi,
            settings.elevenlabs_voice_id_english), ""
    return MockVoiceProvider(), "ElevenLabs key .env mein nahi hai, isliye test awaaz lagi hai (asli boli nahi)."

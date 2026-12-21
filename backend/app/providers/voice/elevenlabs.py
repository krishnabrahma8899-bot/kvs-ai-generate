"""ElevenLabs voice provider: Hindi + English, har character ki alag awaaz.
Key sirf .env se (ELEVENLABS_API_KEY)."""
import pathlib
import httpx
from app.providers.voice.base import VoiceProvider
from app.providers.voice.emotion import ELEVENLABS_SETTINGS


class ElevenLabsVoiceProvider(VoiceProvider):
    name = "elevenlabs"

    def __init__(self, api_key: str, default_voice_hi: str, default_voice_en: str):
        self.api_key = api_key
        self.defaults = {"hi": default_voice_hi, "en": default_voice_en}

    def synthesize(self, text, language, speaker, voice_id, out_path, emotion="neutral"):
        chosen = voice_id or self.defaults.get(language, "")
        if not chosen:
            raise RuntimeError(
                "ElevenLabs voice id nahi mili. .env mein ELEVENLABS_VOICE_ID_HINDI / "
                "ELEVENLABS_VOICE_ID_ENGLISH bharo, ya character ke liye voice id do.")
        resp = httpx.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{chosen}",
            headers={"xi-api-key": self.api_key, "Content-Type": "application/json"},
            json={"text": text, "model_id": "eleven_multilingual_v2",
                  "voice_settings": ELEVENLABS_SETTINGS.get(emotion, ELEVENLABS_SETTINGS["neutral"])},
            timeout=120)
        resp.raise_for_status()
        pathlib.Path(out_path).write_bytes(resp.content)
        return chosen

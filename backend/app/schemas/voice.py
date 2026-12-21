"""Voice generation ke data shapes."""
from pydantic import BaseModel, Field
from app.schemas.script import Scene


class VoiceRequest(BaseModel):
    scene: Scene
    language: str = Field(default="en", pattern="^(en|hi)$")
    clip_url: str = ""                 # diya to voice clip par lag bhi jayegi
    voice_map: dict[str, str] = {}     # character -> ElevenLabs voice id (optional)
    emotion: str = Field(default="auto",
        pattern="^(auto|neutral|happy|sad|angry|fearful|epic|whisper)$")


class VoiceResponse(BaseModel):
    provider: str
    speaker: str
    voice: str
    audio_url: str
    voiced_clip_url: str = ""
    duration_seconds: float
    note: str = ""

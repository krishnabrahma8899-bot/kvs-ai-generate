"""Background music ke data shapes."""
from pydantic import BaseModel, Field


class MusicRequest(BaseModel):
    film_url: str
    mood: str = Field(default="epic", pattern="^(epic|dark|emotional|hopeful|tense)$")
    volume: float = Field(default=0.35, ge=0.0, le=1.0)


class MusicResponse(BaseModel):
    provider: str
    mood: str
    music_url: str
    film_with_music_url: str
    duration_seconds: float
    note: str = ""

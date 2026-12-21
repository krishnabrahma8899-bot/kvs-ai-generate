"""One-click full video ke data shapes."""
from pydantic import BaseModel, Field
from app.schemas.character import Character


class PipelineRequest(BaseModel):
    idea: str = Field(min_length=3, max_length=4000)
    language: str = Field(default="en", pattern="^(en|hi)$")
    style: str = Field(default="cinematic dark fantasy", max_length=200)
    duration_seconds: int = Field(default=60, ge=10, le=600)
    provider: str = "mock"
    music_mood: str = Field(default="epic", pattern="^(epic|dark|emotional|hopeful|tense)$")
    scene_duration_seconds: int = Field(default=8, ge=3, le=15)
    characters: list[Character] = []
    lip_sync: bool = False

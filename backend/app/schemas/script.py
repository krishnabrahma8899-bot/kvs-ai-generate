"""Script generator ke data shapes (request/response)."""
from pydantic import BaseModel, Field


class Scene(BaseModel):
    scene_number: int
    title: str
    visual_prompt: str
    dialogue: str = ""
    speaker: str = "Narrator"
    camera_move: str = "slow push-in"
    mood: str = "cinematic"
    location: str = ""
    duration_seconds: int = 8


class ScriptRequest(BaseModel):
    idea: str = Field(min_length=3, max_length=4000)
    language: str = Field(default="en", pattern="^(en|hi)$")
    scene_count: int = Field(default=6, ge=1, le=120)
    style: str = Field(default="cinematic dark fantasy", max_length=200)
    scene_duration_seconds: int = Field(default=8, ge=3, le=30)


class ScriptResponse(BaseModel):
    title: str
    language: str
    provider: str
    scenes: list[Scene]

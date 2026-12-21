"""Sound effects ke data shapes."""
from pydantic import BaseModel, Field
from app.schemas.script import Scene


class SfxRequest(BaseModel):
    scene: Scene
    sfx_type: str = Field(default="auto",
        pattern="^(auto|rain|ocean|wind|thunder|fire|sword|magic|none)$")
    clip_url: str = ""
    volume: float = Field(default=0.35, ge=0.0, le=1.0)


class SfxResponse(BaseModel):
    provider: str
    sfx_type: str
    audio_url: str
    clip_with_sfx_url: str = ""
    note: str = ""

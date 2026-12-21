"""Character consistency ke data shapes."""
from pydantic import BaseModel, Field


class Character(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    locked_description: str = Field(default="", max_length=1000)
    seed: int = Field(default=42, ge=0, le=2_147_483_647)
    reference_image_url: str = ""

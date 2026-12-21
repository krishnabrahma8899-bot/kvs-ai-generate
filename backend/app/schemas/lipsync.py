"""Lip sync ke data shapes."""
from pydantic import BaseModel, Field


class LipSyncRequest(BaseModel):
    clip_url: str
    audio_url: str = ""        # voice audio; diya to clip par lagega bhi
    dialogue: str = Field(default="", max_length=1000)
    speaker: str = ""


class LipSyncResponse(BaseModel):
    provider: str
    clip_url: str
    note: str = ""

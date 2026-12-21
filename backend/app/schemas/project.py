"""Project save/resume ke data shapes."""
from typing import Any
from pydantic import BaseModel, Field


class ProjectSave(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    data: dict[str, Any] = {}


class ProjectSummary(BaseModel):
    id: str
    name: str
    updated_at: str
    scene_count: int


class ProjectDetail(ProjectSummary):
    data: dict[str, Any]

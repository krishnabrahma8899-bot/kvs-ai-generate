"""Video generation ke data shapes."""
from pydantic import BaseModel, Field
from app.schemas.character import Character
from app.schemas.script import Scene


class EstimateRequest(BaseModel):
    provider: str = "mock"
    duration_seconds: int = Field(default=8, ge=1, le=60)
    scene_count: int = Field(default=1, ge=1, le=200)


class EstimateResponse(BaseModel):
    provider: str
    rate_usd_per_second: float
    duration_seconds: int
    scene_count: int
    total_usd: float
    note: str


class GenerateOneRequest(BaseModel):
    provider: str = "mock"
    scene: Scene
    characters: list[Character] = []


class GenerateOneResponse(BaseModel):
    provider: str
    requested_provider: str
    clip_url: str
    duration_seconds: int
    estimated_cost_usd: float
    note: str = ""


class GenerateAllRequest(BaseModel):
    provider: str = "mock"
    scenes: list[Scene] = Field(min_length=1, max_length=200)
    characters: list[Character] = []
    batch_size: int = Field(default=10, ge=1, le=50)


class JobSceneStatus(BaseModel):
    scene_number: int
    status: str
    clip_url: str = ""
    provider: str = ""
    note: str = ""
    error: str = ""
    attempts: int = 0
    estimated_cost_usd: float = 0.0


class JobStatus(BaseModel):
    job_id: str
    requested_provider: str
    status: str
    total: int
    done: int
    failed: int
    progress_percent: int
    current_batch: int = 0
    total_batches: int = 1
    total_estimated_cost_usd: float
    scenes: list[JobSceneStatus]


class JoinRequest(BaseModel):
    clip_urls: list[str] = Field(min_length=1, max_length=200)
    crossfade_seconds: float = Field(default=0.0, ge=0.0, le=2.0)
    color_look: str = Field(default="none",
        pattern="^(none|cinematic|dark_fantasy|anime|realistic)$")


class JoinResponse(BaseModel):
    film_url: str
    duration_seconds: float
    clip_count: int


class ExportRequest(BaseModel):
    film_url: str
    title: str = "AI Video Studio Film"
    subtitles_url: str = ""     # SRT file; diya to subtitles film par jalenge
    burn_subtitles: bool = False


class ExportResponse(BaseModel):
    export_url: str
    download_url: str
    filename: str
    duration_seconds: float
    size_mb: float
    resolution: str
    video_codec: str
    audio_codec: str


class ImageToVideoRequest(BaseModel):
    provider: str = "mock"
    image_url: str
    prompt: str = Field(default="", max_length=2000)
    duration_seconds: int = Field(default=8, ge=1, le=30)
    seed: int | None = None


class VolumeRequest(BaseModel):
    film_url: str
    volume: float = Field(default=1.0, ge=0.0, le=2.0)


class SubtitleScene(BaseModel):
    dialogue: str = ""
    speaker: str = ""
    duration_seconds: float = 8


class SubtitlesRequest(BaseModel):
    scenes: list[SubtitleScene] = Field(min_length=1, max_length=300)


class ThumbnailRequest(BaseModel):
    film_url: str
    title: str = "AI Video Studio"


class ZipRequest(BaseModel):
    clip_urls: list[str] = Field(min_length=1, max_length=300)

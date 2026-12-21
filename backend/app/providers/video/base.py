"""Har video provider ka common interface + cost rates.
Rates takreeban (approx) hain, provider ki website par final price check karo."""
from abc import ABC, abstractmethod
import pathlib
from app.schemas.script import Scene

# USD per second, approx
RATES_USD_PER_SECOND = {
    "mock": 0.0,
    "kling": 0.10,
    "veo": 0.40,
    "runway": 0.05,
    "luma": 0.08,
}


class VideoProvider(ABC):
    name: str = "base"

    @property
    def rate_usd_per_second(self) -> float:
        return RATES_USD_PER_SECOND.get(self.name, 0.0)

    def estimate_usd(self, duration_seconds: int, scene_count: int = 1) -> float:
        return round(self.rate_usd_per_second * duration_seconds * scene_count, 4)

    @abstractmethod
    def generate(self, scene: Scene, out_path: pathlib.Path, seed: int | None = None,
                 reference_image_url: str = "") -> pathlib.Path:
        """Scene ka video bana kar out_path par MP4 save karo."""
        ...


    def generate_from_image(self, scene: Scene, image_path: pathlib.Path,
                            out_path: pathlib.Path, seed: int | None = None) -> pathlib.Path:
        """Image se video. Jo provider support nahi karta, woh saaf bolega."""
        raise NotImplementedError(f"{self.name} provider image-to-video support nahi karta")

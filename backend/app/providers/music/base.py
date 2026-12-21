"""Music provider ka common interface."""
from abc import ABC, abstractmethod
import pathlib


class MusicProvider(ABC):
    name: str = "base"

    @abstractmethod
    def generate(self, mood: str, duration_seconds: float, out_path: pathlib.Path) -> None:
        """Mood ke hisaab se background music bana kar mp3 save karo."""
        ...

"""SFX provider ka common interface."""
from abc import ABC, abstractmethod
import pathlib


class SfxProvider(ABC):
    name: str = "base"

    @abstractmethod
    def generate(self, sfx_type: str, duration_seconds: float, out_path: pathlib.Path) -> None:
        ...

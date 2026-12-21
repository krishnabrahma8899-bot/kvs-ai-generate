"""Lip sync provider ka common interface."""
from abc import ABC, abstractmethod
import pathlib


class LipSyncProvider(ABC):
    name: str = "base"

    @abstractmethod
    def apply(self, clip_path: pathlib.Path, audio_path: pathlib.Path | None,
              dialogue: str, speaker: str, out_path: pathlib.Path) -> None:
        """Clip ke chehre ke honth dialogue/awaaz ke saath milao."""
        ...

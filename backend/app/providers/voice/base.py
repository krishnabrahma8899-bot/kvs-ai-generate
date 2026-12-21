"""Voice provider ka common interface."""
from abc import ABC, abstractmethod
import pathlib


class VoiceProvider(ABC):
    name: str = "base"

    @abstractmethod
    def synthesize(self, text: str, language: str, speaker: str,
                   voice_id: str, out_path: pathlib.Path, emotion: str = "neutral") -> str:
        """Awaaz bana kar out_path (mp3) par save karo. Voice ka naam/id lautao."""
        ...

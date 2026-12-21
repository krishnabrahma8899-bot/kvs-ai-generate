"""Har script provider ka common interface. Naya provider jodna ho to
bas ye class implement karo, baaki app nahi badlegi."""
from abc import ABC, abstractmethod
from app.schemas.script import ScriptRequest, ScriptResponse


class ScriptProvider(ABC):
    name: str = "base"

    @abstractmethod
    def generate(self, request: ScriptRequest) -> ScriptResponse:
        ...

"""Claude API provider: idea se asli scene list banata hai.
Key sirf .env se aati hai (ANTHROPIC_API_KEY)."""
import json
import httpx
from app.providers.script.base import ScriptProvider
from app.schemas.script import Scene, ScriptRequest, ScriptResponse

SYSTEM = """You are a cinematic short-film script writer. Reply with ONLY valid JSON, no markdown.
Shape: {"title": str, "scenes": [{"title": str, "visual_prompt": str, "dialogue": str,
"speaker": str, "camera_move": str, "mood": str, "location": str}]}
visual_prompt must be a detailed text-to-video prompt: subject, action, environment,
lighting, camera, photorealistic cinematic 16:9, no text, no watermark.
dialogue is one or two spoken lines in the requested language."""


class ClaudeScriptProvider(ScriptProvider):
    name = "claude"

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model or "claude-sonnet-4-5"

    def generate(self, request: ScriptRequest) -> ScriptResponse:
        lang = "Hindi (Devanagari script)" if request.language == "hi" else "English"
        user = (f"Story idea: {request.idea}\nStyle: {request.style}\n"
                f"Scenes needed: exactly {request.scene_count}\nDialogue language: {lang}")
        resp = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json={"model": self.model, "max_tokens": min(64000, 1200 * request.scene_count), "system": SYSTEM,
                  "messages": [{"role": "user", "content": user}]},
            timeout=120,
        )
        resp.raise_for_status()
        text = "".join(b.get("text", "") for b in resp.json()["content"] if b.get("type") == "text")
        data = json.loads(text[text.index("{"):text.rindex("}") + 1])
        scenes = [Scene(scene_number=i + 1, duration_seconds=request.scene_duration_seconds, **s)
                  for i, s in enumerate(data["scenes"][:request.scene_count])]
        return ScriptResponse(title=data.get("title", "Untitled Film"),
                              language=request.language, provider=self.name, scenes=scenes)

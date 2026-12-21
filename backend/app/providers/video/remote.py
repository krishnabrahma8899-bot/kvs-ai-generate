"""Asli API providers (Kling / Veo / Runway / Luma).
Runway ka API flow implemented hai. Baaki providers ka interface taiyaar hai;
unke API endpoints provider ke docs ke hisaab se yahin jode jayenge -
app ka baaki code nahi badlega. Key sirf .env se aati hai."""
import base64
import pathlib
import time
import httpx
from app.providers.video.base import VideoProvider
from app.schemas.script import Scene


class RunwayVideoProvider(VideoProvider):
    name = "runway"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, scene: Scene, out_path: pathlib.Path, seed: int | None = None,
                 reference_image_url: str = "") -> pathlib.Path:
        headers = {"Authorization": f"Bearer {self.api_key}",
                   "X-Runway-Version": "2024-11-06", "Content-Type": "application/json"}
        resp = httpx.post("https://api.dev.runwayml.com/v1/text_to_video", headers=headers, json={
            "model": "gen4_turbo",
            "promptText": scene.visual_prompt[:1000],
            "ratio": "1280:720",
            "duration": min(10, max(5, scene.duration_seconds)),
            **({"seed": seed} if seed is not None else {}),
        }, timeout=60)
        resp.raise_for_status()
        task_id = resp.json()["id"]
        for _ in range(120):
            time.sleep(5)
            task = httpx.get(f"https://api.dev.runwayml.com/v1/tasks/{task_id}",
                             headers=headers, timeout=30).json()
            if task.get("status") == "SUCCEEDED":
                video = httpx.get(task["output"][0], timeout=120)
                video.raise_for_status()
                out_path.write_bytes(video.content)
                return out_path
            if task.get("status") == "FAILED":
                raise RuntimeError(f"Runway generation failed: {task}")
        raise TimeoutError("Runway generation timed out")


    def generate_from_image(self, scene, image_path, out_path, seed=None):
        mime = "image/png" if str(image_path).lower().endswith(".png") else "image/jpeg"
        data_uri = f"data:{mime};base64," + base64.b64encode(pathlib.Path(image_path).read_bytes()).decode()
        headers = {"Authorization": f"Bearer {self.api_key}",
                   "X-Runway-Version": "2024-11-06", "Content-Type": "application/json"}
        resp = httpx.post("https://api.dev.runwayml.com/v1/image_to_video", headers=headers, json={
            "model": "gen4_turbo",
            "promptImage": data_uri,
            "promptText": scene.visual_prompt[:1000],
            "ratio": "1280:720",
            "duration": min(10, max(5, scene.duration_seconds)),
            **({"seed": seed} if seed is not None else {}),
        }, timeout=60)
        resp.raise_for_status()
        task_id = resp.json()["id"]
        for _ in range(120):
            time.sleep(5)
            task = httpx.get(f"https://api.dev.runwayml.com/v1/tasks/{task_id}",
                             headers=headers, timeout=30).json()
            if task.get("status") == "SUCCEEDED":
                video = httpx.get(task["output"][0], timeout=120)
                video.raise_for_status()
                out_path.write_bytes(video.content)
                return out_path
            if task.get("status") == "FAILED":
                raise RuntimeError(f"Runway image-to-video failed: {task}")
        raise TimeoutError("Runway image-to-video timed out")


class PendingVideoProvider(VideoProvider):
    """Jis provider ka API flow abhi nahi juda, uske liye saaf message."""

    def __init__(self, name: str, api_key: str):
        self.name = name
        self.api_key = api_key

    def generate(self, scene: Scene, out_path: pathlib.Path, seed: int | None = None,
                 reference_image_url: str = "") -> pathlib.Path:
        raise NotImplementedError(
            f"{self.name} provider ka API flow abhi nahi juda hai. "
            "Abhi mock ya runway use karo; ye provider isi file mein plug-in hoga.")

"""Asli lip sync API (Sync.so): chehre ke honth awaaz ke saath hilte hain.
Chahiye: LIPSYNC_API_KEY (.env) aur LIPSYNC_PUBLIC_BASE_URL, jahan se
clip/audio internet par khul sakein (jaise preview tunnel ka link)."""
import pathlib
import time

import httpx

from app.providers.lipsync.base import LipSyncProvider


class SyncApiLipSyncProvider(LipSyncProvider):
    name = "sync-api"

    def __init__(self, api_key: str, public_base_url: str, media_root: pathlib.Path):
        self.api_key = api_key
        self.public_base_url = public_base_url.rstrip("/")
        self.media_root = media_root

    def _public_url(self, path: pathlib.Path) -> str:
        relative = path.resolve().relative_to(self.media_root.resolve())
        return f"{self.public_base_url}/media/{relative.as_posix()}"

    def apply(self, clip_path, audio_path, dialogue, speaker, out_path):
        if audio_path is None:
            raise RuntimeError("Lip sync ke liye voice audio chahiye")
        headers = {"x-api-key": self.api_key, "Content-Type": "application/json"}
        resp = httpx.post("https://api.sync.so/v2/generate", headers=headers, json={
            "model": "lipsync-2",
            "input": [
                {"type": "video", "url": self._public_url(clip_path)},
                {"type": "audio", "url": self._public_url(audio_path)},
            ],
        }, timeout=60)
        resp.raise_for_status()
        job_id = resp.json()["id"]
        for _ in range(120):
            time.sleep(5)
            job = httpx.get(f"https://api.sync.so/v2/generate/{job_id}",
                            headers=headers, timeout=30).json()
            if job.get("status") == "COMPLETED":
                video = httpx.get(job["outputUrl"], timeout=180)
                video.raise_for_status()
                out_path.write_bytes(video.content)
                return
            if job.get("status") in ("FAILED", "REJECTED"):
                raise RuntimeError(f"Lip sync API failed: {job}")
        raise TimeoutError("Lip sync API timed out")

"""Lip sync API: ek scene clip par voice + lip sync lagao."""
import uuid
from fastapi import APIRouter, HTTPException
from app.providers.lipsync import get_lipsync_provider
from app.schemas.lipsync import LipSyncRequest, LipSyncResponse
from app.services.storage import storage_dir

router = APIRouter(prefix="/api/lipsync", tags=["lipsync"])


def _resolve(url: str):
    if not url.startswith("/media/"):
        raise HTTPException(400, f"Galat url: {url}")
    base = storage_dir().resolve()
    path = (base / url.removeprefix("/media/")).resolve()
    if base not in path.parents or not path.exists():
        raise HTTPException(404, f"File nahi mili: {url}")
    return path


@router.post("/apply", response_model=LipSyncResponse)
def apply_lipsync(req: LipSyncRequest):
    clip_path = _resolve(req.clip_url)
    audio_path = _resolve(req.audio_url) if req.audio_url else None
    provider, note = get_lipsync_provider()
    out_path = storage_dir() / "clips" / f"{clip_path.stem}_lipsync_{uuid.uuid4().hex[:6]}.mp4"
    try:
        provider.apply(clip_path, audio_path, req.dialogue, req.speaker, out_path)
    except Exception as exc:
        raise HTTPException(502, str(exc)) from exc
    return LipSyncResponse(provider=provider.name,
                           clip_url=f"/media/clips/{out_path.name}", note=note)

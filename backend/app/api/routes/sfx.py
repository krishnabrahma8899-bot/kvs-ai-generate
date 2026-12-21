"""SFX API: scene ke hisaab se sound effect banao aur clip par lagao."""
import uuid
from fastapi import APIRouter, HTTPException
from app.providers.sfx import get_sfx_provider, suggest_sfx
from app.schemas.sfx import SfxRequest, SfxResponse
from app.services.sfx_attach import attach_sfx
from app.services.storage import storage_dir

router = APIRouter(prefix="/api/sfx", tags=["sfx"])


@router.post("/generate", response_model=SfxResponse)
def generate_sfx(req: SfxRequest):
    sfx_type = req.sfx_type
    if sfx_type == "auto":
        sfx_type = suggest_sfx(f"{req.scene.visual_prompt} {req.scene.dialogue} {req.scene.location}")
    if sfx_type == "none":
        return SfxResponse(provider="none", sfx_type="none", audio_url="",
                           clip_with_sfx_url=req.clip_url, note="Is scene mein SFX nahi lagaya.")
    provider, note = get_sfx_provider()
    audio_dir = storage_dir() / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    sfx_path = audio_dir / f"sfx_{sfx_type}_scene{req.scene.scene_number}_{uuid.uuid4().hex[:8]}.mp3"
    try:
        provider.generate(sfx_type, max(1.0, float(req.scene.duration_seconds)), sfx_path)
    except Exception as exc:
        raise HTTPException(502, str(exc)) from exc

    clip_url = ""
    if req.clip_url:
        if not req.clip_url.startswith("/media/"):
            raise HTTPException(400, f"Galat clip url: {req.clip_url}")
        base = storage_dir().resolve()
        clip_path = (base / req.clip_url.removeprefix("/media/")).resolve()
        if base not in clip_path.parents or not clip_path.exists():
            raise HTTPException(404, "Clip nahi mila")
        try:
            out = attach_sfx(clip_path, sfx_path, req.volume)
            clip_url = f"/media/clips/{out.name}"
        except Exception as exc:
            raise HTTPException(502, str(exc)) from exc
    return SfxResponse(provider=provider.name, sfx_type=sfx_type,
                       audio_url=f"/media/audio/{sfx_path.name}",
                       clip_with_sfx_url=clip_url, note=note)

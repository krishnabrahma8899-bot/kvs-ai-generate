"""Voice API: ek scene ki awaaz banao aur clip par lagao."""
import uuid
from fastapi import APIRouter, HTTPException
from app.providers.voice import get_voice_provider
from app.providers.voice.emotion import resolve_emotion
from app.schemas.voice import VoiceRequest, VoiceResponse
from app.services.join import probe_duration
from app.services.storage import storage_dir
from app.services.voice_attach import attach_voice

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/generate", response_model=VoiceResponse)
def generate_voice(req: VoiceRequest):
    if not req.scene.dialogue.strip():
        raise HTTPException(400, "Is scene mein dialogue khaali hai")
    provider, note = get_voice_provider()
    audio_dir = storage_dir() / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    audio_path = audio_dir / f"scene_{req.scene.scene_number}_{uuid.uuid4().hex[:8]}.mp3"
    try:
        emotion = resolve_emotion(req.emotion, req.scene.mood)
        voice = provider.synthesize(req.scene.dialogue, req.language, req.scene.speaker,
                                    req.voice_map.get(req.scene.speaker, ""), audio_path,
                                    emotion=emotion)
    except Exception as exc:
        raise HTTPException(502, f"Voice generation failed: {exc}") from exc

    voiced_url = ""
    if req.clip_url:
        if not req.clip_url.startswith("/media/"):
            raise HTTPException(400, f"Galat clip url: {req.clip_url}")
        base = storage_dir().resolve()
        clip_path = (base / req.clip_url.removeprefix("/media/")).resolve()
        if base not in clip_path.parents or not clip_path.exists():
            raise HTTPException(404, "Clip nahi mila")
        try:
            voiced = attach_voice(clip_path, audio_path)
            voiced_url = f"/media/clips/{voiced.name}"
        except Exception as exc:
            raise HTTPException(502, str(exc)) from exc

    return VoiceResponse(
        provider=provider.name, speaker=req.scene.speaker, voice=voice,
        audio_url=f"/media/audio/{audio_path.name}", voiced_clip_url=voiced_url,
        duration_seconds=probe_duration(audio_path), note=note)

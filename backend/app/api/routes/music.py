"""Music API: film ke liye background music banao aur ducking ke saath lagao."""
import uuid
from fastapi import APIRouter, HTTPException
from app.providers.music import get_music_provider
from app.schemas.music import MusicRequest, MusicResponse
from app.services.join import probe_duration
from app.services.music_attach import attach_music
from app.services.storage import storage_dir

router = APIRouter(prefix="/api/music", tags=["music"])


@router.post("/attach", response_model=MusicResponse)
def attach(req: MusicRequest):
    if not req.film_url.startswith("/media/"):
        raise HTTPException(400, f"Galat film url: {req.film_url}")
    base = storage_dir().resolve()
    film_path = (base / req.film_url.removeprefix("/media/")).resolve()
    if base not in film_path.parents or not film_path.exists():
        raise HTTPException(404, "Film nahi mili, pehle film jodo")
    duration = probe_duration(film_path)
    provider, note = get_music_provider()
    audio_dir = storage_dir() / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    music_path = audio_dir / f"music_{req.mood}_{uuid.uuid4().hex[:8]}.mp3"
    try:
        provider.generate(req.mood, max(1.0, duration), music_path)
        film_with_music = attach_music(film_path, music_path, req.volume)
    except Exception as exc:
        raise HTTPException(502, str(exc)) from exc
    return MusicResponse(
        provider=provider.name, mood=req.mood,
        music_url=f"/media/audio/{music_path.name}",
        film_with_music_url=f"/media/exports/{film_with_music.name}",
        duration_seconds=duration, note=note)

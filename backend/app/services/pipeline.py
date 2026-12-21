"""One-click full video pipeline:
idea -> outline/scenes (chapters mein) -> clips -> voice -> music -> join -> final MP4.
Pause/resume ke saath, ek hi progress."""
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

from app.providers.music import get_music_provider
from app.providers.script import get_script_provider
from app.providers.video import get_video_provider
from app.providers.voice import get_voice_provider
from app.schemas.pipeline import PipelineRequest
from app.schemas.script import ScriptRequest
from app.services import spend
from app.services.characters import apply_characters, reference_image_path
from app.services.export import export_film
from app.services.join import join_clips, probe_duration
from app.services.music_attach import attach_music
from app.services.storage import clips_dir, storage_dir
from app.services.voice_attach import attach_voice

_jobs: dict[str, dict] = {}
_lock = threading.Lock()
_executor = ThreadPoolExecutor(max_workers=3)


def _set(job_id: str, **updates) -> None:
    with _lock:
        _jobs[job_id].update(updates)


def _wait_if_paused(job_id: str) -> None:
    while True:
        with _lock:
            paused = _jobs[job_id].get("paused", False)
        if not paused:
            return
        time.sleep(0.5)


def _run(job_id: str, req: PipelineRequest) -> None:
    try:
        scene_count = max(1, round(req.duration_seconds / req.scene_duration_seconds))
        _set(job_id, stage="Script aur outline ban raha hai", total_scenes=scene_count)
        script = get_script_provider().generate(ScriptRequest(
            idea=req.idea, language=req.language, scene_count=scene_count,
            style=req.style, scene_duration_seconds=req.scene_duration_seconds))
        chapters = []
        for i in range(0, len(script.scenes), 10):
            chunk = script.scenes[i:i + 10]
            chapters.append({"chapter": len(chapters) + 1,
                             "scenes": f"{chunk[0].scene_number}-{chunk[-1].scene_number}",
                             "title": chunk[0].title})
        _set(job_id, title=script.title, chapters=chapters,
             scenes=[s.model_dump() for s in script.scenes])

        provider, note = get_video_provider(req.provider)
        voice_provider, _ = get_voice_provider()
        clip_paths: list = [None] * len(script.scenes)
        done_counter = {"n": 0}

        def make_scene(index: int, scene) -> None:
            _wait_if_paused(job_id)
            filename = f"pipeline_scene_{scene.scene_number}_{uuid.uuid4().hex[:8]}.mp4"
            out = clips_dir() / filename
            last_error = None
            for attempt in range(3):
                try:
                    locked_scene, seed, reference = apply_characters(scene, req.characters)
                    ref_path = reference_image_path(reference)
                    if ref_path is not None:
                        provider.generate_from_image(locked_scene, ref_path, out, seed=seed)
                    else:
                        provider.generate(locked_scene, out, seed=seed, reference_image_url=reference)
                    last_error = None
                    break
                except Exception as exc:
                    last_error = exc
                    time.sleep(1)
            if last_error is not None:
                raise last_error
            spend.record_spend(provider.estimate_usd(scene.duration_seconds))
            # Voice lagao
            if scene.dialogue.strip():
                audio_dir = storage_dir() / "audio"
                audio_dir.mkdir(parents=True, exist_ok=True)
                audio_path = audio_dir / f"pipeline_voice_{scene.scene_number}_{uuid.uuid4().hex[:8]}.mp3"
                from app.providers.voice.emotion import resolve_emotion
                voice_provider.synthesize(scene.dialogue, req.language, scene.speaker, "", audio_path,
                                          emotion=resolve_emotion("auto", scene.mood))
                out = attach_voice(out, audio_path)
                if req.lip_sync:
                    from app.providers.lipsync import get_lipsync_provider
                    lip_provider, _ = get_lipsync_provider()
                    lip_out = clips_dir() / f"pipeline_lipsync_{scene.scene_number}_{uuid.uuid4().hex[:8]}.mp4"
                    lip_provider.apply(out, audio_path, scene.dialogue, scene.speaker, lip_out)
                    out = lip_out
            clip_paths[index] = out
            with _lock:
                done_counter["n"] += 1
                _jobs[job_id]["done_scenes"] = done_counter["n"]
                _jobs[job_id]["stage"] = f"Scene {done_counter['n']}/{len(script.scenes)} taiyaar"

        # Chapters (10-10 ke batch) mein clips banao
        for start in range(0, len(script.scenes), 10):
            _wait_if_paused(job_id)
            batch = list(enumerate(script.scenes))[start:start + 10]
            _set(job_id, stage=f"Chapter {start // 10 + 1} ke scenes ban rahe hain")
            futures = [_executor.submit(make_scene, i, s) for i, s in batch]
            for f in futures:
                f.result()

        _wait_if_paused(job_id)
        _set(job_id, stage="Clips jodkar film ban rahi hai")
        film = join_clips(clip_paths)

        _set(job_id, stage="Background music lag raha hai")
        music_provider, _ = get_music_provider()
        music_path = storage_dir() / "audio" / f"pipeline_music_{uuid.uuid4().hex[:8]}.mp3"
        music_provider.generate(req.music_mood, max(1.0, probe_duration(film)), music_path)
        film = attach_music(film, music_path, 0.35)

        _set(job_id, stage="Final MP4 export ho raha hai")
        final = export_film(film, script.title)
        _set(job_id, status="done", stage="Film taiyaar hai",
             film_url=f"/media/exports/{final.name}",
             download_url=f"/api/video/download/{final.name}",
             duration_seconds=probe_duration(final), note=note)
    except Exception as exc:
        _set(job_id, status="failed", stage="Kuch gadbad hui", error=str(exc))


def start_pipeline(req: PipelineRequest) -> str:
    job_id = uuid.uuid4().hex[:12]
    with _lock:
        _jobs[job_id] = {"job_id": job_id, "status": "running", "paused": False,
                         "stage": "Shuru ho raha hai", "title": "", "chapters": [],
                         "scenes": [], "done_scenes": 0, "total_scenes": 0,
                         "film_url": "", "download_url": "", "duration_seconds": 0,
                         "error": "", "note": ""}
    threading.Thread(target=_run, args=(job_id, req), daemon=True).start()
    return job_id


def get_pipeline(job_id: str) -> dict | None:
    with _lock:
        job = _jobs.get(job_id)
        if job is None:
            return None
        result = dict(job)
    total = result["total_scenes"] or 1
    result["progress_percent"] = 100 if result["status"] == "done" else round(
        90 * result["done_scenes"] / total)
    return result


def set_paused(job_id: str, paused: bool) -> bool:
    with _lock:
        if job_id not in _jobs:
            return False
        _jobs[job_id]["paused"] = paused
        if paused:
            _jobs[job_id]["stage"] = "Ruka hua hai (pause)"
        return True

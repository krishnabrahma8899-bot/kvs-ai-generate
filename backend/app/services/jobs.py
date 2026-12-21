"""Background job manager: saare scenes ek saath banao, progress dekho,
sirf fail hue scenes dobara try karo.

Abhi jobs backend ki memory mein rehte hain (server restart par job list saaf).
Projects save karna Step 15 mein database mein aayega."""
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from app.providers.video import get_video_provider
from app.schemas.character import Character
from app.schemas.script import Scene
from app.services.characters import apply_characters, reference_image_path
from app.services import spend
from app.services.storage import clips_dir

_executor = ThreadPoolExecutor(max_workers=3)
_jobs: dict[str, dict] = {}
_lock = threading.Lock()


def _run_scene(job_id: str, index: int) -> None:
    with _lock:
        job = _jobs[job_id]
        entry = job["scenes"][index]
        entry["status"] = "running"
        entry["attempts"] += 1
        scene: Scene = entry["_scene"]
        requested = job["requested_provider"]
        characters = job.get("characters", [])
    provider, note = get_video_provider(requested)
    filename = f"scene_{scene.scene_number}_{uuid.uuid4().hex[:8]}.mp4"
    try:
        locked_scene, seed, reference = apply_characters(scene, characters)
        last_error = None
        for attempt in range(3):  # pehli koshish + 2 auto-retry
            try:
                ref_path = reference_image_path(reference)
                if ref_path is not None:
                    provider.generate_from_image(locked_scene, ref_path, clips_dir() / filename, seed=seed)
                else:
                    provider.generate(locked_scene, clips_dir() / filename, seed=seed, reference_image_url=reference)
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                if attempt < 2:
                    import time
                    time.sleep(1)
                    with _lock:
                        entry["attempts"] += 1
        if last_error is not None:
            raise last_error
        spend.record_spend(provider.estimate_usd(scene.duration_seconds))
        with _lock:
            entry.update(status="done", clip_url=f"/media/clips/{filename}",
                         provider=provider.name, note=note, error="",
                         estimated_cost_usd=provider.estimate_usd(scene.duration_seconds))
    except Exception as exc:
        with _lock:
            entry.update(status="failed", error=str(exc), provider=provider.name, note=note)


def _run_batches(job_id: str, batch_size: int) -> None:
    """Scenes batch-batch mein banao, taaki lambi film mein provider par
    ek saath bojh na pade aur rate limit na lage."""
    with _lock:
        total = len(_jobs[job_id]["scenes"])
    batches = [list(range(i, min(i + batch_size, total))) for i in range(0, total, batch_size)]
    for batch_number, batch in enumerate(batches, start=1):
        with _lock:
            _jobs[job_id]["current_batch"] = batch_number
            _jobs[job_id]["total_batches"] = len(batches)
        futures = [_executor.submit(_run_scene, job_id, i) for i in batch]
        for f in futures:
            f.result()


def create_job(requested_provider: str, scenes: list[Scene], characters: list[Character] | None = None,
               batch_size: int = 10) -> str:
    job_id = uuid.uuid4().hex[:12]
    with _lock:
        _jobs[job_id] = {
            "job_id": job_id,
            "requested_provider": requested_provider,
            "characters": characters or [],
            "scenes": [{
                "scene_number": s.scene_number, "status": "pending", "clip_url": "",
                "provider": "", "note": "", "error": "", "attempts": 0,
                "estimated_cost_usd": 0.0, "_scene": s,
            } for s in scenes],
        }
    with _lock:
        _jobs[job_id]["current_batch"] = 0
        _jobs[job_id]["total_batches"] = max(1, (len(scenes) + batch_size - 1) // batch_size)
    threading.Thread(target=_run_batches, args=(job_id, batch_size), daemon=True).start()
    return job_id


def retry_failed(job_id: str) -> int:
    """Sirf fail hue scenes dobara chalao. Kitne retry hue, woh number lautao."""
    with _lock:
        job = _jobs.get(job_id)
        if job is None:
            return -1
        indexes = [i for i, e in enumerate(job["scenes"]) if e["status"] == "failed"]
        for i in indexes:
            job["scenes"][i]["status"] = "pending"
            job["scenes"][i]["error"] = ""
    for i in indexes:
        _executor.submit(_run_scene, job_id, i)
    return len(indexes)


def get_job(job_id: str) -> dict | None:
    with _lock:
        job = _jobs.get(job_id)
        if job is None:
            return None
        scenes = [{k: v for k, v in e.items() if not k.startswith("_")} for e in job["scenes"]]
    total = len(scenes)
    done = sum(1 for s in scenes if s["status"] == "done")
    failed = sum(1 for s in scenes if s["status"] == "failed")
    running = sum(1 for s in scenes if s["status"] in ("pending", "running"))
    return {
        "job_id": job_id,
        "requested_provider": job["requested_provider"],
        "status": "running" if running else ("done_with_failures" if failed else "done"),
        "total": total, "done": done, "failed": failed,
        "progress_percent": round(100 * (done + failed) / total) if total else 100,
        "current_batch": job.get("current_batch", 0),
        "total_batches": job.get("total_batches", 1),
        "total_estimated_cost_usd": round(sum(s["estimated_cost_usd"] for s in scenes), 4),
        "scenes": scenes,
    }

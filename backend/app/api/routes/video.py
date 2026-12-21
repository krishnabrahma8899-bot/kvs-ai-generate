"""Video API: pehle cost estimate, phir ek scene ka video."""
import uuid
from fastapi import APIRouter, File, HTTPException, UploadFile
from app.providers.video import get_video_provider
from app.providers.video.base import RATES_USD_PER_SECOND
from app.schemas.video import (EstimateRequest, EstimateResponse, GenerateAllRequest,
                               GenerateOneRequest, GenerateOneResponse, ExportRequest, ExportResponse, ImageToVideoRequest, SubtitlesRequest, ThumbnailRequest, VolumeRequest, ZipRequest, JobStatus, JoinRequest, JoinResponse)
from app.services import jobs, spend
from app.services.characters import apply_characters, reference_image_path
from app.services.export import export_film, probe_streams
from app.services.join import join_clips, probe_duration
from fastapi.responses import FileResponse
from app.services.storage import storage_dir
from app.services.storage import clips_dir

router = APIRouter(prefix="/api/video", tags=["video"])


@router.post("/estimate", response_model=EstimateResponse)
def estimate(req: EstimateRequest):
    provider = req.provider.lower()
    if provider not in RATES_USD_PER_SECOND:
        raise HTTPException(400, f"Unknown provider: {provider}")
    rate = RATES_USD_PER_SECOND[provider]
    return EstimateResponse(
        provider=provider, rate_usd_per_second=rate,
        duration_seconds=req.duration_seconds, scene_count=req.scene_count,
        total_usd=round(rate * req.duration_seconds * req.scene_count, 4),
        note="Rate approx hai; final price provider ki website par check karo. Mock hamesha free hai.",
    )


@router.post("/generate-one", response_model=GenerateOneResponse)
def generate_one(req: GenerateOneRequest):
    provider, note = get_video_provider(req.provider)
    cap_error = spend.check_cap(provider.estimate_usd(req.scene.duration_seconds))
    if cap_error:
        raise HTTPException(402, cap_error)
    filename = f"scene_{req.scene.scene_number}_{uuid.uuid4().hex[:8]}.mp4"
    out_path = clips_dir() / filename
    try:
        locked_scene, seed, reference = apply_characters(req.scene, req.characters)
        ref_path = reference_image_path(reference)
        if ref_path is not None:
            # Reference photo hai to usi se video: chehra har scene mein wahi
            provider.generate_from_image(locked_scene, ref_path, out_path, seed=seed)
        else:
            provider.generate(locked_scene, out_path, seed=seed, reference_image_url=reference)
    except NotImplementedError as exc:
        raise HTTPException(501, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, f"Video generation failed: {exc}") from exc
    spend.record_spend(provider.estimate_usd(req.scene.duration_seconds))
    return GenerateOneResponse(
        provider=provider.name, requested_provider=req.provider,
        clip_url=f"/media/clips/{filename}",
        duration_seconds=req.scene.duration_seconds,
        estimated_cost_usd=provider.estimate_usd(req.scene.duration_seconds),
        note=note,
    )


@router.post("/generate-all", response_model=JobStatus)
def generate_all(req: GenerateAllRequest):
    provider, _ = get_video_provider(req.provider)
    projected = sum(provider.estimate_usd(s.duration_seconds) for s in req.scenes)
    cap_error = spend.check_cap(projected)
    if cap_error:
        raise HTTPException(402, cap_error)
    job_id = jobs.create_job(req.provider, req.scenes, req.characters, req.batch_size)
    return jobs.get_job(job_id)


@router.get("/jobs/{job_id}", response_model=JobStatus)
def job_status(job_id: str):
    job = jobs.get_job(job_id)
    if job is None:
        raise HTTPException(404, "Job nahi mila (server restart hua hoga)")
    return job


@router.post("/jobs/{job_id}/retry-failed", response_model=JobStatus)
def retry_failed(job_id: str):
    count = jobs.retry_failed(job_id)
    if count < 0:
        raise HTTPException(404, "Job nahi mila (server restart hua hoga)")
    return jobs.get_job(job_id)


@router.post("/join", response_model=JoinResponse)
def join(req: JoinRequest):
    base = storage_dir().resolve()
    paths = []
    for url in req.clip_urls:
        # Sirf apne /media/ wale clips hi jod sakte hain, bahar ki file nahi
        if not url.startswith("/media/"):
            raise HTTPException(400, f"Galat clip url: {url}")
        path = (base / url.removeprefix("/media/")).resolve()
        if base not in path.parents:
            raise HTTPException(400, f"Galat clip url: {url}")
        paths.append(path)
    try:
        film = join_clips(paths, crossfade_seconds=req.crossfade_seconds, color_look=req.color_look)
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, str(exc)) from exc
    return JoinResponse(film_url=f"/media/exports/{film.name}",
                        duration_seconds=probe_duration(film), clip_count=len(paths))


@router.post("/export", response_model=ExportResponse)
def export(req: ExportRequest):
    if not req.film_url.startswith("/media/"):
        raise HTTPException(400, f"Galat film url: {req.film_url}")
    base = storage_dir().resolve()
    film_path = (base / req.film_url.removeprefix("/media/")).resolve()
    if base not in film_path.parents or not film_path.exists():
        raise HTTPException(404, "Film nahi mili, pehle film jodo")
    try:
        subtitles_path = None
        if req.burn_subtitles and req.subtitles_url:
            if not req.subtitles_url.startswith("/media/"):
                raise HTTPException(400, "Galat subtitles url")
            candidate = (base / req.subtitles_url.removeprefix("/media/")).resolve()
            if base in candidate.parents and candidate.exists():
                subtitles_path = candidate
        out = export_film(film_path, req.title, subtitles_path=subtitles_path)
    except Exception as exc:
        raise HTTPException(502, str(exc)) from exc
    info = probe_streams(out)
    codecs = info.get("codec_name", [])
    width = (info.get("width") or ["1920"])[0]
    height = (info.get("height") or ["1080"])[0]
    return ExportResponse(
        export_url=f"/media/exports/{out.name}",
        download_url=f"/api/video/download/{out.name}",
        filename=out.name,
        duration_seconds=probe_duration(out),
        size_mb=round(out.stat().st_size / (1024 * 1024), 2),
        resolution=f"{width}x{height}",
        video_codec=codecs[0] if codecs else "",
        audio_codec=codecs[1] if len(codecs) > 1 else "",
    )


@router.get("/download/{filename}")
def download(filename: str):
    exports = (storage_dir() / "exports").resolve()
    path = (exports / filename).resolve()
    if exports not in path.parents or not path.exists():
        raise HTTPException(404, "File nahi mili")
    media = "application/zip" if filename.endswith(".zip") else "video/mp4"
    return FileResponse(path, media_type=media, filename=filename)


@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    suffix = "." + (file.filename or "").rsplit(".", 1)[-1].lower()
    if suffix not in (".png", ".jpg", ".jpeg", ".webp"):
        raise HTTPException(400, "Sirf PNG, JPG ya WEBP image chalegi")
    data = await file.read()
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(400, "Image 15 MB se badi hai")
    uploads = storage_dir() / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    name = f"image_{uuid.uuid4().hex[:8]}{suffix}"
    (uploads / name).write_bytes(data)
    return {"image_url": f"/media/uploads/{name}"}


@router.post("/image-to-video", response_model=GenerateOneResponse)
def image_to_video(req: ImageToVideoRequest):
    if not req.image_url.startswith("/media/"):
        raise HTTPException(400, f"Galat image url: {req.image_url}")
    base = storage_dir().resolve()
    image_path = (base / req.image_url.removeprefix("/media/")).resolve()
    if base not in image_path.parents or not image_path.exists():
        raise HTTPException(404, "Image nahi mili, pehle upload karo")
    from app.schemas.script import Scene
    scene = Scene(scene_number=1, title="Image Scene",
                  visual_prompt=req.prompt or "cinematic slow camera movement",
                  duration_seconds=req.duration_seconds)
    provider, note = get_video_provider(req.provider)
    filename = f"image_scene_{uuid.uuid4().hex[:8]}.mp4"
    out_path = clips_dir() / filename
    try:
        provider.generate_from_image(scene, image_path, out_path, seed=req.seed)
    except NotImplementedError as exc:
        raise HTTPException(501, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, f"Image-to-video failed: {exc}") from exc
    spend.record_spend(provider.estimate_usd(req.scene.duration_seconds))
    return GenerateOneResponse(
        provider=provider.name, requested_provider=req.provider,
        clip_url=f"/media/clips/{filename}",
        duration_seconds=req.duration_seconds,
        estimated_cost_usd=provider.estimate_usd(req.duration_seconds), note=note)


@router.post("/adjust-volume", response_model=JoinResponse)
def adjust_volume(req: VolumeRequest):
    """Film ki kul awaaz ghatao ya badhao (0 = band, 1 = jaisi hai, 2 = dugni)."""
    if not req.film_url.startswith("/media/"):
        raise HTTPException(400, f"Galat film url: {req.film_url}")
    base = storage_dir().resolve()
    film_path = (base / req.film_url.removeprefix("/media/")).resolve()
    if base not in film_path.parents or not film_path.exists():
        raise HTTPException(404, "Film nahi mili")
    import subprocess
    out_path = storage_dir() / "exports" / f"{film_path.stem}_vol_{uuid.uuid4().hex[:6]}.mp4"
    cmd = ["ffmpeg", "-y", "-i", str(film_path),
           "-map", "0:v", "-map", "0:a?",
           "-c:v", "copy", "-af", f"volume={req.volume}",
           "-c:a", "aac", "-b:a", "192k", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    if result.returncode != 0 or not out_path.exists():
        raise HTTPException(502, f"Volume adjust failed: {result.stderr[-500:]}")
    return JoinResponse(film_url=f"/media/exports/{out_path.name}",
                        duration_seconds=probe_duration(out_path), clip_count=1)


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


@router.post("/subtitles")
def make_subtitles(req: SubtitlesRequest):
    """Scenes ke dialogue se SRT subtitles banao (Hindi/English dono chalenge)."""
    lines = []
    start = 0.0
    number = 1
    for scene in req.scenes:
        end = start + max(0.5, scene.duration_seconds)
        if scene.dialogue.strip():
            text = f"{scene.speaker}: {scene.dialogue}" if scene.speaker else scene.dialogue
            lines.append(f"{number}\n{_srt_time(start)} --> {_srt_time(end)}\n{text}\n")
            number += 1
        start = end
    exports = storage_dir() / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    name = f"subtitles_{uuid.uuid4().hex[:8]}.srt"
    (exports / name).write_text("\n".join(lines), encoding="utf-8")
    return {"subtitles_url": f"/media/exports/{name}", "lines": number - 1}


@router.post("/thumbnail")
def make_thumbnail(req: ThumbnailRequest):
    """Film ke beech se frame lekar title wala thumbnail banao (1280x720)."""
    if not req.film_url.startswith("/media/"):
        raise HTTPException(400, f"Galat film url: {req.film_url}")
    base = storage_dir().resolve()
    film_path = (base / req.film_url.removeprefix("/media/")).resolve()
    if base not in film_path.parents or not film_path.exists():
        raise HTTPException(404, "Film nahi mili")
    import subprocess
    import textwrap
    exports = storage_dir() / "exports"
    name = f"thumbnail_{uuid.uuid4().hex[:8]}.jpg"
    out_path = exports / name
    title_file = exports / f"thumb_title_{uuid.uuid4().hex[:6]}.txt"
    title_file.write_text("\n".join(textwrap.wrap(req.title, width=22)), encoding="utf-8")
    seek = max(0.5, probe_duration(film_path) * 0.35)
    vf = ("scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,"
          "eq=contrast=1.15:saturation=1.2,"
          f"drawtext=textfile='{title_file}':fontcolor=white:fontsize=64:"
          "x=(w-text_w)/2:y=h-text_h-50:shadowcolor=black:shadowx=3:shadowy=3:line_spacing=10")
    cmd = ["ffmpeg", "-y", "-ss", str(seek), "-i", str(film_path),
           "-frames:v", "1", "-vf", vf, "-q:v", "2", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    title_file.unlink(missing_ok=True)
    if result.returncode != 0 or not out_path.exists():
        raise HTTPException(502, f"Thumbnail failed: {result.stderr[-500:]}")
    return {"thumbnail_url": f"/media/exports/{name}"}


@router.post("/export-vertical", response_model=ExportResponse)
def export_vertical(req: ExportRequest):
    """Shorts/Reels ke liye 9:16 vertical version (1080x1920).
    Peeche dhundla background, beech mein poori film - kuch katega nahi."""
    if not req.film_url.startswith("/media/"):
        raise HTTPException(400, f"Galat film url: {req.film_url}")
    base = storage_dir().resolve()
    film_path = (base / req.film_url.removeprefix("/media/")).resolve()
    if base not in film_path.parents or not film_path.exists():
        raise HTTPException(404, "Film nahi mili")
    import subprocess
    from app.services.export import slugify
    out_path = storage_dir() / "exports" / f"{slugify(req.title)}_vertical_{uuid.uuid4().hex[:6]}.mp4"
    vf = ("split[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
          "gblur=sigma=40,eq=brightness=-0.15[bg];"
          "[b]scale=1080:-2[fg];"
          "[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=24,format=yuv420p")
    cmd = ["ffmpeg", "-y", "-i", str(film_path),
           "-filter_complex", vf,
           "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if result.returncode != 0 or not out_path.exists():
        raise HTTPException(502, f"Vertical export failed: {result.stderr[-600:]}")
    info = probe_streams(out_path)
    codecs = info.get("codec_name", [])
    return ExportResponse(
        export_url=f"/media/exports/{out_path.name}",
        download_url=f"/api/video/download/{out_path.name}",
        filename=out_path.name, duration_seconds=probe_duration(out_path),
        size_mb=round(out_path.stat().st_size / (1024 * 1024), 2),
        resolution="1080x1920",
        video_codec=codecs[0] if codecs else "",
        audio_codec=codecs[1] if len(codecs) > 1 else "")


@router.post("/zip-clips")
def zip_clips(req: ZipRequest):
    """Saare clips ek zip file mein download ke liye."""
    import zipfile
    base = storage_dir().resolve()
    exports = storage_dir() / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    name = f"clips_{uuid.uuid4().hex[:8]}.zip"
    zip_path = exports / name
    added = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for index, url in enumerate(req.clip_urls, start=1):
            if not url.startswith("/media/"):
                continue
            path = (base / url.removeprefix("/media/")).resolve()
            if base in path.parents and path.exists():
                archive.write(path, arcname=f"scene_{index:03d}{path.suffix}")
                added += 1
    if added == 0:
        zip_path.unlink(missing_ok=True)
        raise HTTPException(404, "Koi clip nahi mila")
    return {"zip_url": f"/media/exports/{name}",
            "download_url": f"/api/video/download/{name}",
            "clip_count": added,
            "size_mb": round(zip_path.stat().st_size / (1024 * 1024), 2)}

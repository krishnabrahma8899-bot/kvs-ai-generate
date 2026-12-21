"""Final export: pakki 1080p MP4 (H.264 video + AAC audio).
YouTube par upload ke liye taiyaar format, awaaz ka level bhi barabar (loudnorm)."""
import pathlib
import re
import subprocess
import uuid
from app.services.storage import storage_dir


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", title.strip()).strip("_").lower()
    return slug[:60] or "ai_video_studio_film"


def export_film(film_path: pathlib.Path, title: str, subtitles_path: pathlib.Path | None = None) -> pathlib.Path:
    exports = storage_dir() / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    out_path = exports / f"{slugify(title)}_{uuid.uuid4().hex[:6]}.mp4"
    cmd = ["ffmpeg", "-y", "-i", str(film_path),
           "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,"
                  "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p"
                  + (f",subtitles='{subtitles_path}':force_style='FontSize=22,"
                     "PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=1,Outline=2,MarginV=40'"
                     if subtitles_path else ""),
           "-af", "aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-profile:v", "high", "-level", "4.1",
           "-c:a", "aac", "-b:a", "192k", "-ac", "2",
           "-movflags", "+faststart", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    if result.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"Export failed: {result.stderr[-800:]}")
    return out_path


def probe_streams(path: pathlib.Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,width,height:format=duration,size",
         "-of", "default=noprint_wrappers=1", str(path)],
        capture_output=True, text=True, timeout=30)
    info = {}
    for line in result.stdout.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            info.setdefault(k, []).append(v)
    return info

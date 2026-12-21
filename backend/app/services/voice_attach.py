"""Voice ko scene clip par lagao: asli clip ki awaaz halki karke voice upar."""
import pathlib
import subprocess
import uuid
from app.services.storage import storage_dir


def attach_voice(clip_path: pathlib.Path, audio_path: pathlib.Path) -> pathlib.Path:
    from app.services.join import probe_duration
    duration = max(1.0, probe_duration(clip_path))
    clips = storage_dir() / "clips"
    out_path = clips / f"{clip_path.stem}_voiced_{uuid.uuid4().hex[:6]}.mp4"
    cmd = ["ffmpeg", "-y", "-i", str(clip_path), "-i", str(audio_path),
           "-filter_complex",
           "[0:a]volume=0.25[bg];[1:a]aresample=48000,apad[voice];"
           "[bg][voice]amix=inputs=2:duration=first:dropout_transition=0[aout]",
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(duration), str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0 or not out_path.exists():
        # Clip mein audio track hi na ho to sirf voice lagao
        cmd = ["ffmpeg", "-y", "-i", str(clip_path), "-i", str(audio_path),
               "-filter_complex", "[1:a]aresample=48000,apad[aout]",
               "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac",
               "-b:a", "192k", "-t", str(duration), str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Voice attach failed: {result.stderr[-600:]}")
    return out_path

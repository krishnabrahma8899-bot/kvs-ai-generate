"""SFX ko scene clip par lagao (clip ki awaaz ke neeche halki si)."""
import pathlib
import subprocess
import uuid
from app.services.storage import storage_dir


def attach_sfx(clip_path: pathlib.Path, sfx_path: pathlib.Path, volume: float = 0.35) -> pathlib.Path:
    clips = storage_dir() / "clips"
    out_path = clips / f"{clip_path.stem}_sfx_{uuid.uuid4().hex[:6]}.mp4"
    cmd = ["ffmpeg", "-y", "-i", str(clip_path), "-i", str(sfx_path),
           "-filter_complex",
           f"[1:a]aresample=48000,volume={volume},apad[sfx];"
           "[0:a]aresample=48000[main];"
           "[main][sfx]amix=inputs=2:duration=first:dropout_transition=0[aout]",
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0 or not out_path.exists():
        # Clip mein audio track hi na ho to sirf SFX lagao
        cmd = ["ffmpeg", "-y", "-i", str(clip_path), "-i", str(sfx_path),
               "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
               "-b:a", "192k", "-shortest", str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"SFX attach failed: {result.stderr[-600:]}")
    return out_path

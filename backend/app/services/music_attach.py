"""Music film par lagao, dialogue aate hi music apne aap dheema (ducking).
FFmpeg sidechaincompress: dialogue ki awaaz music ko dabati hai."""
import pathlib
import subprocess
import uuid
from app.services.storage import storage_dir


def attach_music(film_path: pathlib.Path, music_path: pathlib.Path,
                 volume: float = 0.35) -> pathlib.Path:
    exports = storage_dir() / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    out_path = exports / f"{film_path.stem}_music_{uuid.uuid4().hex[:6]}.mp4"
    filter_complex = (
        f"[1:a]aresample=48000,volume={volume}[music];"
        "[0:a]aresample=48000,asplit=2[dialogue][sidechain];"
        "[music][sidechain]sidechaincompress=threshold=0.02:ratio=8:attack=50:release=600[ducked];"
        "[dialogue][ducked]amix=inputs=2:duration=first:dropout_transition=0[aout]")
    cmd = ["ffmpeg", "-y", "-i", str(film_path), "-stream_loop", "-1", "-i", str(music_path),
           "-filter_complex", filter_complex,
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if result.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"Music attach failed: {result.stderr[-700:]}")
    return out_path

"""FFmpeg se saare clips jodkar ek film banao.
Har clip ko 1920x1080, 24fps par normalize karte hain taaki alag-alag
providers ke clips bhi bina atke jud jayein. Jiski awaaz nahi, use khaamosh
audio track milta hai (asli voice Step 6 mein lagegi)."""
import pathlib
import subprocess
import uuid

from app.services.storage import storage_dir


def _has_audio(path: pathlib.Path) -> bool:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
         "stream=codec_type", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, timeout=30)
    return "audio" in result.stdout


def probe_duration(path: pathlib.Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, timeout=30)
    try:
        return round(float(result.stdout.strip()), 2)
    except ValueError:
        return 0.0


COLOR_LOOKS = {
    "none": "",
    "cinematic": "eq=contrast=1.12:saturation=1.05:brightness=-0.02,colorbalance=rs=0.05:bs=-0.05",
    "dark_fantasy": "eq=contrast=1.2:saturation=0.85:brightness=-0.05,colorbalance=bs=0.08:rs=-0.03",
    "anime": "eq=contrast=1.05:saturation=1.45:brightness=0.03",
    "realistic": "eq=contrast=1.03:saturation=1.0",
}


def join_clips(clip_paths: list[pathlib.Path], crossfade_seconds: float = 0.0,
               color_look: str = "none") -> pathlib.Path:
    if not clip_paths:
        raise ValueError("Koi clip nahi diya")
    for p in clip_paths:
        if not p.exists():
            raise FileNotFoundError(f"Clip nahi mila: {p.name}")
    exports = storage_dir() / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    out_path = exports / f"film_{uuid.uuid4().hex[:8]}.mp4"

    cmd = ["ffmpeg", "-y"]
    for p in clip_paths:
        cmd += ["-i", str(p)]
    # Jin clips mein awaaz nahi, unke liye khaamosh audio input jodo
    silent_inputs = []
    for i, p in enumerate(clip_paths):
        if not _has_audio(p):
            silent_inputs.append(i)
            cmd += ["-f", "lavfi", "-t", str(max(1.0, probe_duration(p))),
                    "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    silent_index = {scene_i: len(clip_paths) + n for n, scene_i in enumerate(silent_inputs)}

    look = COLOR_LOOKS.get(color_look, "")
    filters = []
    for i in range(len(clip_paths)):
        vf = (f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,"
              f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p")
        if look:
            vf += f",{look}"
        filters.append(vf + f"[v{i}]")
        audio_src = silent_index.get(i, i)
        filters.append(f"[{audio_src}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
    if crossfade_seconds > 0 and len(clip_paths) > 1:
        durations = [max(0.5, probe_duration(p)) for p in clip_paths]
        fade = min(crossfade_seconds, min(durations) / 2)
        v_label, a_label = "v0", "a0"
        offset = durations[0] - fade
        for i in range(1, len(clip_paths)):
            filters.append(f"[{v_label}][v{i}]xfade=transition=fade:duration={fade}:offset={offset:.2f}[vx{i}]")
            filters.append(f"[{a_label}][a{i}]acrossfade=d={fade}[ax{i}]")
            v_label, a_label = f"vx{i}", f"ax{i}"
            offset += durations[i] - fade
        filters.append(f"[{v_label}]null[vout]")
        filters.append(f"[{a_label}]anull[aout]")
    else:
        concat_inputs = "".join(f"[v{i}][a{i}]" for i in range(len(clip_paths)))
        filters.append(f"{concat_inputs}concat=n={len(clip_paths)}:v=1:a=1[vout][aout]")

    cmd += ["-filter_complex", ";".join(filters),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", str(out_path)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if result.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"Film join failed: {result.stderr[-800:]}")
    return out_path

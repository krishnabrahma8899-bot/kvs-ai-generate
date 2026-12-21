"""Mock video provider: bina API key ke asli MP4 clip banata hai (FFmpeg se).
Ye test clip hai - rang-biranga cinematic gradient + scene title.
Asli AI video ke liye .env mein provider ki key bharo."""
import pathlib
import subprocess
from app.providers.video.base import VideoProvider
from app.schemas.script import Scene


def _escape(text: str) -> str:
    return text.replace("\\", "").replace(":", "\\:").replace("'", "").replace("%", "%%")[:60]


class MockVideoProvider(VideoProvider):
    name = "mock"

    def generate(self, scene: Scene, out_path: pathlib.Path, seed: int | None = None,
                 reference_image_url: str = "") -> pathlib.Path:
        duration = max(1, scene.duration_seconds)
        # Fixed seed = har scene mein wahi rang (character consistency ka test roop)
        palettes = [
            ("0x0b1026", "0x1d3a5f", "0x6b4a1f", "0x10231c"),
            ("0x1a0b26", "0x3a1d5f", "0x8f2d56", "0x12081f"),
            ("0x26160b", "0x5f3a1d", "0xb8860b", "0x1c1006"),
            ("0x0b2618", "0x1d5f3a", "0x2d8f6b", "0x061c10"),
            ("0x260b0b", "0x5f1d1d", "0x8f2d2d", "0x1c0606"),
        ]
        colors = palettes[(seed or 0) % len(palettes)]
        title = _escape(f"Scene {scene.scene_number}: {scene.title}")
        vf = (
            "vignette,fade=t=in:st=0:d=0.6,"
            f"fade=t=out:st={max(0.0, duration - 0.6)}:d=0.6,"
            f"drawtext=text='{title}':fontcolor=white:fontsize=54:"
            "x=(w-text_w)/2:y=(h-text_h)/2:shadowcolor=black:shadowx=2:shadowy=2"
        )
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"gradients=s=1920x1080:c0={colors[0]}:c1={colors[1]}:c2={colors[2]}:c3={colors[3]}:speed=0.02:d={duration}:r=24",
            "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p", "-t", str(duration),
            str(out_path),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Mock video failed: {result.stderr[-500:]}")
        return out_path


    def generate_from_image(self, scene, image_path, out_path, seed=None):
        """Mock image-to-video: photo par slow cinematic zoom (Ken Burns)."""
        duration = max(1, scene.duration_seconds)
        frames = duration * 24
        vf = (
            "scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,"
            f"zoompan=z='min(zoom+0.0008,1.25)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            "s=1920x1080:fps=24,"
            f"fade=t=in:st=0:d=0.5,fade=t=out:st={max(0.0, duration - 0.5)}:d=0.5,format=yuv420p"
        )
        cmd = ["ffmpeg", "-y", "-loop", "1", "-i", str(image_path),
               "-vf", vf, "-t", str(duration),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-pix_fmt", "yuv420p", str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Image-to-video failed: {result.stderr[-600:]}")
        return out_path

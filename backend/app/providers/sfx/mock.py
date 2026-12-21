"""Mock SFX: bina key ke FFmpeg se banayi hui awaazein.
Asli SFX library/API baad mein isi jagah plug-in hogi."""
import pathlib
import subprocess
from app.providers.sfx.base import SfxProvider

# Har effect ka FFmpeg recipe: (lavfi source, audio filter)
RECIPES = {
    "rain": ("anoisesrc=color=pink:amplitude=0.6:sample_rate=48000",
             "highpass=f=400,lowpass=f=1400,volume=0.5"),
    "ocean": ("anoisesrc=color=brown:amplitude=0.9:sample_rate=48000",
              "lowpass=f=600,tremolo=f=0.12:d=0.7,volume=0.8"),
    "wind": ("anoisesrc=color=pink:amplitude=0.7:sample_rate=48000",
             "lowpass=f=450,tremolo=f=0.2:d=0.6,volume=0.7"),
    "thunder": ("anoisesrc=color=brown:amplitude=1.0:sample_rate=48000",
                "lowpass=f=130,volume=1.2"),
    "fire": ("anoisesrc=color=pink:amplitude=0.5:sample_rate=48000",
             "highpass=f=900,lowpass=f=4200,tremolo=f=7:d=0.5,volume=0.35"),
    "sword": ("sine=frequency=2400:sample_rate=48000",
              "afade=t=out:st=0.05:d=0.7,volume=0.25,apad"),
    "magic": ("sine=frequency=1320:sample_rate=48000",
              "tremolo=f=6:d=0.8,volume=0.2"),
}

KEYWORDS = {
    "rain": ["rain", "baarish", "storm", "monsoon"],
    "ocean": ["sea", "ocean", "samundar", "wave", "beach", "mermaid", "fisherman", "boat", "harbour", "harbor"],
    "wind": ["wind", "hawa", "mountain", "cliff", "desert"],
    "thunder": ["thunder", "lightning", "bijli"],
    "fire": ["fire", "aag", "flame", "torch", "burning", "campfire"],
    "sword": ["sword", "talwaar", "battle", "fight", "warrior", "blade"],
    "magic": ["magic", "jaadu", "spell", "glowing", "pearl", "crystal", "star"],
}


def suggest_sfx(text: str) -> str:
    lowered = text.lower()
    for sfx, words in KEYWORDS.items():
        if any(w in lowered for w in words):
            return sfx
    return "wind"


class MockSfxProvider(SfxProvider):
    name = "mock"

    def generate(self, sfx_type, duration_seconds, out_path):
        source, audio_filter = RECIPES[sfx_type]
        fade_out = max(0.0, duration_seconds - 0.8)
        cmd = ["ffmpeg", "-y", "-f", "lavfi", "-t", str(duration_seconds), "-i", source,
               "-af", f"{audio_filter},afade=t=in:d=0.4,afade=t=out:st={fade_out}:d=0.8",
               "-t", str(duration_seconds),
               "-c:a", "libmp3lame", "-b:a", "128k", str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"SFX failed: {result.stderr[-500:]}")

"""Mock voice: bina key ke test awaaz (halki si dhun, har character ki
alag pitch). Asli boli ke liye .env mein ELEVENLABS_API_KEY bharo."""
import hashlib
import pathlib
import subprocess
from app.providers.voice.base import VoiceProvider


class MockVoiceProvider(VoiceProvider):
    name = "mock"

    def synthesize(self, text, language, speaker, voice_id, out_path, emotion="neutral"):
        # Har character ki apni pitch, taaki alag-alag awaaz ka ehsaas ho
        digest = int(hashlib.md5(speaker.encode()).hexdigest()[:4], 16)
        from app.providers.voice.emotion import MOCK_TONE
        pitch_mul, tempo_mul = MOCK_TONE.get(emotion, (1.0, 1.0))
        freq = int((140 + (digest % 160)) * pitch_mul)   # har character + emotion ki pitch
        words = max(1, len(text.split()))
        duration = min(20.0, max(1.5, words / (2.2 * tempo_mul)))
        cmd = ["ffmpeg", "-y", "-f", "lavfi",
               "-i", f"sine=frequency={freq}:duration={duration}:sample_rate=48000",
               "-af", f"volume=0.12,afade=t=in:d=0.2,afade=t=out:st={duration - 0.3}:d=0.3,"
                      "vibrato=f=5:d=0.3",
               "-c:a", "libmp3lame", "-b:a", "128k", str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Mock voice failed: {result.stderr[-400:]}")
        return f"mock-{speaker}-{emotion}-{freq}Hz"

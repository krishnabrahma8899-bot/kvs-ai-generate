"""Mock music: bina key ke FFmpeg se ambient chord pad.
Har mood ke apne sur hain. Asli music API baad mein isi jagah plug-in hogi."""
import pathlib
import subprocess
from app.providers.music.base import MusicProvider

# Mood -> chord ke sur (Hz)
CHORDS = {
    "epic": [110.0, 164.8, 220.0, 329.6],       # A minor, bada
    "dark": [98.0, 116.5, 146.8, 196.0],        # G minor, gehra
    "emotional": [130.8, 196.0, 261.6, 329.6],  # C major, naram
    "hopeful": [146.8, 220.0, 293.7, 440.0],    # D major, roshan
    "tense": [103.8, 155.6, 207.7, 311.1],      # Ab, bechain
}


class MockMusicProvider(MusicProvider):
    name = "mock"

    def generate(self, mood, duration_seconds, out_path):
        freqs = CHORDS.get(mood, CHORDS["epic"])
        cmd = ["ffmpeg", "-y"]
        for f in freqs:
            cmd += ["-f", "lavfi", "-t", str(duration_seconds),
                    "-i", f"sine=frequency={f}:sample_rate=48000"]
        mix_inputs = "".join(f"[{i}:a]" for i in range(len(freqs)))
        fade_out_start = max(0.0, duration_seconds - 2.0)
        filter_complex = (
            f"{mix_inputs}amix=inputs={len(freqs)}:duration=first,"
            f"tremolo=f=0.15:d=0.4,lowpass=f=900,"
            f"afade=t=in:d=2,afade=t=out:st={fade_out_start}:d=2,"
            f"volume=0.5[aout]")
        cmd += ["-filter_complex", filter_complex, "-map", "[aout]",
                "-c:a", "libmp3lame", "-b:a", "160k", str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Mock music failed: {result.stderr[-500:]}")

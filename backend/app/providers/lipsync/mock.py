"""Mock lip sync: bina key ke test mode.
Asli honth hilana lip-sync API (jaise Sync/Hedra/Wav2Lip) se hoga, woh
isi jagah plug-in hogi. Tab tak ye voice ko clip par pakka lagata hai aur
dialogue ke captions neeche jalata hai, taaki bolne ka samay saaf dikhe."""
import pathlib
import subprocess
import textwrap
from app.providers.lipsync.base import LipSyncProvider


class MockLipSyncProvider(LipSyncProvider):
    name = "mock"

    def apply(self, clip_path, audio_path, dialogue, speaker, out_path):
        # Dialogue ko chhote tukdon mein baanto, har tukda bolne ke samay par dikhe
        from app.services.join import probe_duration
        duration = max(1.0, probe_duration(clip_path))
        words = dialogue.split()
        chunks = [" ".join(words[i:i + 4]) for i in range(0, len(words), 4)] or [""]
        caption_files = []
        filters = []
        per_chunk = duration / len(chunks)
        for idx, chunk in enumerate(chunks):
            if not chunk:
                continue
            text = f"{speaker}: {chunk}" if speaker and idx == 0 else chunk
            wrapped = "\n".join(textwrap.wrap(text, width=42))
            cf = out_path.with_suffix(f".cap{idx}.txt")
            cf.write_text(wrapped, encoding="utf-8")
            caption_files.append(cf)
            start, end = idx * per_chunk, (idx + 1) * per_chunk
            filters.append(
                "drawtext=textfile='" + str(cf) + "':fontcolor=white:fontsize=42:"
                "x=(w-text_w)/2:y=h-text_h-60:box=1:boxcolor=black@0.55:boxborderw=18:"
                f"line_spacing=8:enable='between(t,{start:.2f},{end:.2f})'")
        vf = ",".join(filters) if filters else "null"
        cmd = ["ffmpeg", "-y", "-i", str(clip_path)]
        if audio_path is not None:
            cmd += ["-i", str(audio_path)]
            cmd += ["-filter_complex",
                    f"[0:v]{vf}[vout];[1:a]aresample=48000,apad[aout]",
                    "-map", "[vout]", "-map", "[aout]"]
        else:
            cmd += ["-vf", vf, "-map", "0:v", "-map", "0:a?"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        for cf in caption_files:
            cf.unlink(missing_ok=True)
        if result.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Lip sync (test mode) failed: {result.stderr[-600:]}")

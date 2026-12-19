"""本編ナレーションを章ごとの voice.wav（ステレオ48kHz、-14 LUFS 整音・BGM/SEなし）と
lines.json に分割する。

Usage:
    python3 projects/2026/12/18/christmas-timezone/body/split_chapters.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAD, TAIL, GAP = 0.5, 1.0, 0.45


def find_ffmpeg() -> str:
    for cand in [shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"]:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


def main() -> None:
    ffmpeg = find_ffmpeg()
    rows = json.loads((HERE / "out" / "timing.json").read_text(encoding="utf-8"))["lines"]
    chapters: dict[str, list[dict]] = {}
    for r in rows:
        chapters.setdefault(r["chapter"], []).append(r)

    total_all = 0.0
    for chap, ls in chapters.items():
        out = HERE / "out" / f"ch{int(chap):02d}"
        out.mkdir(parents=True, exist_ok=True)
        frames, meta, t, params = [], [], LEAD, None
        for r in ls:
            with wave.open(str(HERE / r["wav"]), "rb") as w:
                params = params or w.getparams()
                rate, width, ch = w.getframerate(), w.getsampwidth(), w.getnchannels()
                if not frames:
                    frames.append(b"\0" * int(LEAD * rate) * width * ch)
                data = w.readframes(w.getnframes())
            dur = len(data) / rate / width / ch
            meta.append({
                "text": r["text"],
                "kana": r["kana"],
                "start": round(t, 3),
                "dur": round(dur, 3),
                "phrases": r.get("phrases", []),
            })
            frames.append(data)
            frames.append(b"\0" * int(GAP * rate) * width * ch)
            t += dur + GAP
        frames[-1] = b"\0" * int(TAIL * rate) * width * ch
        t += TAIL - GAP

        dry_wav = out / "voice_dry.wav"
        with wave.open(str(dry_wav), "wb") as w:
            w.setparams(params)
            w.writeframes(b"".join(frames))

        # チャンネル方針: BGM・効果音なし、ナレーションのみで -14.0 LUFS / -1.5 dBTP ステレオ48kHzへ整音
        voice_wav = out / "voice.wav"
        af = "pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=11"
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(dry_wav),
             "-af", af, "-ar", "48000", "-ac", "2", str(voice_wav)],
            check=True,
        )
        dry_wav.unlink(missing_ok=True)

        with wave.open(str(voice_wav), "rb") as w:
            actual_t = w.getnframes() / float(w.getframerate())
        (out / "lines.json").write_text(
            json.dumps({"total": round(actual_t, 3), "lines": meta}, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
        total_all += actual_t
        print(f"ch{int(chap):02d}: {actual_t:6.1f} s ({len(meta):2d} lines)")
    print(f"ALL {len(chapters)} CHAPTERS: {total_all:.1f} s ({total_all / 60:.2f} min)")


if __name__ == "__main__":
    main()

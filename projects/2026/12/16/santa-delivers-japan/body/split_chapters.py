"""santa-delivers-japan. Cut the body's narration into one audio track per chapter, so each chapter can be rendered and retaken alone.

    python3 split_chapters.py     # after narration.py; writes out/chNN/voice.wav and out/chNN/lines.json

Each chapter's track starts with LEAD seconds of quiet and ends with TAIL; lines keep narration.py's gaps.
lines.json: [{"text", "kana", "start", "dur"}] with start in seconds from the start of voice.wav.
"""
import json
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAD, TAIL, GAP = 0.5, 1.0, 0.45


def main():
    rows = json.loads((HERE / "out" / "timing.json").read_text())["lines"]
    chapters = {}
    for r in rows:
        chapters.setdefault(r["chapter"], []).append(r)
    for chap, ls in chapters.items():
        out = HERE / "out" / f"ch{int(chap):02d}"
        out.mkdir(parents=True, exist_ok=True)
        frames, meta, t, params = [], [], LEAD, None
        for r in ls:
            with wave.open(str(HERE / r["wav"])) as w:
                params = params or w.getparams()
                rate, width, ch = w.getframerate(), w.getsampwidth(), w.getnchannels()
                if not frames:
                    frames.append(b"\0" * int(LEAD * rate) * width * ch)
                data = w.readframes(w.getnframes())
            meta.append({"text": r["text"], "kana": r["kana"], "start": round(t, 3), "dur": round(len(data) / rate / width / ch, 3)})
            frames.append(data)
            frames.append(b"\0" * int(GAP * rate) * width * ch)
            t += len(data) / rate / width / ch + GAP
        frames[-1] = b"\0" * int(TAIL * rate) * width * ch
        t += TAIL - GAP
        with wave.open(str(out / "voice.wav"), "wb") as w:
            w.setparams(params)
            w.writeframes(b"".join(frames))
        (out / "lines.json").write_text(json.dumps({"total": round(t, 3), "lines": meta}, ensure_ascii=False, indent=1))
        print(chap, round(t, 1), len(meta))


if __name__ == "__main__":
    main()

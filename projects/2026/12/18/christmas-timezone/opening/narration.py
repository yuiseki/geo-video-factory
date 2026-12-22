"""冒頭 (25 秒以内) の語りの合成。VOICEVOX 四国めたん ノーマル、標準速度。

本編と声と読みをそろえるため、合成、読み替え (RESPELL)、読みの検査 (RULES、WRONG) は
body/narration.py の物をそのまま使う。出来る物は本編の章と同じ形:

    opening/out/lines.json  {"total": 秒, "lines": [{"text", "kana", "start", "dur", "phrases"}]}
    opening/out/voice.wav   ステレオ 48 kHz、語りだけで -14 LUFS (BGM と効果音は無い)
    opening/out/kana.txt    全行のカナ (誤読の確認用)

    /usr/bin/python3 projects/2026/12/18/christmas-timezone/opening/narration.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import narration as BN  # noqa: E402

OUT = HERE / "out"
LEAD, TAIL = 0.20, 0.45

# (字幕の文, 次の行までの間)。最初の一声は題と同じ問い、「異変」のせりふと判子は 2 番目。
LINES: list[tuple[str, float]] = [
    ("12月25日の夜7時。いま、地球には日付がいくつあるでしょうか。", 0.30),
    ("答えは3つ。まだ24日の島と、もう26日の島がある、地球の時計の異変です。", 0.32),
    ("地球のクリスマスは全部で何時間でしょうか。24時間でも、48時間でもありません。", 0.32),
    ("世界の418地点の時計で確かめます。", 0.0),
]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    BN.VOICE_DIR = OUT / "voice"
    BN.VOICE_DIR.mkdir(parents=True, exist_ok=True)
    frames: list[bytes] = []
    meta, report, fails = [], [], 0
    t, params = LEAD, None
    for text, gap in LINES:
        wav, kana, phrases = BN.synth(text)
        with wave.open(str(wav), "rb") as w:
            params = params or w.getparams()
            rate, width, nch = w.getframerate(), w.getsampwidth(), w.getnchannels()
            data = w.readframes(w.getnframes())
        if not frames:
            frames.append(b"\0" * (int(LEAD * rate) * width * nch))
        dur = len(data) / rate / width / nch
        bad = BN.check(text, kana)
        fails += bool(bad)
        meta.append({"text": text, "kana": kana, "start": round(t, 3), "dur": round(dur, 3), "phrases": phrases})
        report.append(f"{'NG' if bad else 'ok'} {t:6.2f} {dur:5.2f}  {text}\n   {kana}" + (f"\n   FAIL: {bad}" if bad else ""))
        frames.append(data)
        frames.append(b"\0" * (int(gap * rate) * width * nch))
        t += dur + gap
    frames.append(b"\0" * (int(TAIL * rate) * width * nch))

    dry = OUT / "voice_dry.wav"
    with wave.open(str(dry), "wb") as w:
        w.setparams(params)
        w.writeframes(b"".join(frames))
    voice = OUT / "voice.wav"
    af = "pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(dry), "-af", af, "-ar", "48000", "-ac", "2", str(voice)], check=True)
    dry.unlink(missing_ok=True)
    with wave.open(str(voice), "rb") as w:
        total = w.getnframes() / float(w.getframerate())
    (OUT / "lines.json").write_text(json.dumps({"total": round(total, 3), "lines": meta}, ensure_ascii=False, indent=1), encoding="utf-8")
    report.append(f"opening total {total:.2f} s, {len(meta)} lines, {fails} fail")
    (OUT / "kana.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

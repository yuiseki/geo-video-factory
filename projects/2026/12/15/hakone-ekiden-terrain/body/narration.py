"""語りを章ごとに合成する (VOICEVOX 四国めたん ノーマル ID 2、速度 1.0)。母艦で動かす (ユーザー辞書がここだけにある)。

  python3 body/narration.py          全章
  python3 body/narration.py 3 7      第 3 章と第 7 章だけ

../script.md の章の `語り:` を読み、chNN/audio/{voice.wav, lines.json, kana.txt} を書く。ほかの章のファイルには触れない。
行ごとの声は out/voice/ に取り置くので、直した行だけが合成し直される。冒頭 (opening/narration.py) もこの build() を使う。
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE = HERE / "out/voice"
URL = "http://127.0.0.1:50021"
SPEAKER, SPEED, RATE = 2, 1.0, 48000
LEAD, GAP, TAIL = 0.5, 0.45, 1.0

# 字幕の表記 → VOICEVOX に渡す表記。上から順に当てる。
RESPELL: list[tuple[str, str]] = [
    ("1km2分", "1キロメートル、2分"),       # 「平方キロメートル」と読まれる
    ("1km3分", "1キロメートル、3分"),
    ("を下ります", "をくだります"),
    ("さらに下ります", "さらにくだります"),
    ("山道", "やまみち"),
    ("遊行寺坂", "ゆぎょうじざか"),
    ("六郷橋", "ロクゴウバシ"),
    ("平地", "へいち"),
    ("2乗", "にじょう"),
    ("今井正人", "いまいまさと"),
    ("柏原竜二", "かしわばらりゅうじ"),
    ("神野大地", "かみのだいち"),
    ("金栗四三", "カナクリシソウ"),
    ("金栗", "カナクリ"),
]


def spoken(s):
    for a, b in RESPELL:
        s = s.replace(a, b)
    return re.sub(r"(\d)m(?![a-zA-Z])", r"\1メートル", s)      # 「200m」は「エム」と読まれる


def post(path, params, body=None):
    req = urllib.request.Request(f"{URL}/{path}?" + urllib.parse.urlencode(params), method="POST",
                                 data=json.dumps(body).encode() if body is not None else b"", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def phrases(q):
    t, out = q["prePhonemeLength"], []
    for ap in q["accent_phrases"]:
        out.append(["".join(m["text"] for m in ap["moras"]), round(t, 3)])
        t += sum((m["consonant_length"] or 0) + m["vowel_length"] for m in ap["moras"])
        if ap["pause_mora"]:
            t += ap["pause_mora"]["vowel_length"]
    return out


def synth(s):
    sp = spoken(s)
    key = hashlib.sha1(f"{SPEAKER}:{SPEED}:{RATE}:{sp}".encode()).hexdigest()[:16]
    wav, meta = VOICE / f"{key}.wav", VOICE / f"{key}.json"
    if not (wav.exists() and meta.exists()):
        VOICE.mkdir(parents=True, exist_ok=True)
        q = json.loads(post("audio_query", {"text": sp, "speaker": SPEAKER}))
        q.update(speedScale=SPEED, outputSamplingRate=RATE)
        wav.write_bytes(post("synthesis", {"speaker": SPEAKER}, q))
        meta.write_text(json.dumps({"kana": q["kana"], "phrases": phrases(q), "spoken": sp}, ensure_ascii=False), encoding="utf-8")
    return wav, json.loads(meta.read_text(encoding="utf-8"))


def build(lines, folder):
    """lines (字幕の文字列) を 1 本の声にして folder/audio/ に置く。"""
    out = Path(folder) / "audio"
    out.mkdir(parents=True, exist_ok=True)
    silence = lambda sec: b"\0\0" * int(sec * RATE)
    data, rows, t = [silence(LEAD)], [], LEAD
    for i, s in enumerate(lines):
        wav, m = synth(s)
        with wave.open(str(wav)) as w:
            assert (w.getframerate(), w.getsampwidth(), w.getnchannels()) == (RATE, 2, 1)
            pcm = w.readframes(w.getnframes())
        dur = len(pcm) / 2 / RATE
        rows.append({"text": s, "start": round(t, 3), "dur": round(dur, 3), "phrases": m["phrases"], "kana": m["kana"]})
        gap = TAIL if i == len(lines) - 1 else GAP
        data += [pcm, silence(gap)]
        t += dur + gap
    dry = out / "dry.wav"
    with wave.open(str(dry), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(data))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(dry), "-af",
                    "pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(RATE), "-t", f"{t:.3f}", str(out / "voice.wav")], check=True)
    dry.unlink()
    (out / "lines.json").write_text(json.dumps({"total": round(t, 3), "lines": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "kana.txt").write_text("".join(f"{i:2d} {r['start']:6.2f} {r['text']}\n     {r['kana']}\n" for i, r in enumerate(rows)), encoding="utf-8")
    print(f"{Path(folder).name}: {t:6.1f} s, {len(rows)} lines")
    return t


def chapters():
    out, n, on = {}, None, False
    for raw in (HERE.parent / "script.md").read_text(encoding="utf-8").splitlines():
        if raw.startswith("## "):
            m = re.match(r"## (\d+)\. ", raw)
            n, on = (int(m[1]) if m else None), False
        elif raw.strip() == "語り:":
            on = n is not None
        elif raw.strip().endswith(":") and not raw.startswith("- "):
            on = False
        elif on and (m := re.match(r"- 「(.+)」\s*$", raw)):
            out.setdefault(n, []).append(m[1])
    return out


if __name__ == "__main__":
    ch = chapters()
    pick = [int(a) for a in sys.argv[1:]] or sorted(ch)
    total = sum(build(ch[n], HERE / f"ch{n:02d}") for n in pick)
    print(f"total {total:.1f} s ({total / 60:.2f} min)")

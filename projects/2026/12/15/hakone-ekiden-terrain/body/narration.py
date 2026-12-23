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

from PIL import ImageFont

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


SUB, SUB_W = 80, 1830      # 字幕の字の大きさと、1 行の幅の上限 (px)。common.py の finish() もこの大きさで描く
BREAK = "はがをにでともへ"
# 規則では不自然な所で切れる行の、字幕の切れ目
CUTS = [("順位が動く余地の", "いちばん"), ("ただし、毎回", "5区が"), ("地元の青年団が", "たいまつで"), ("雪の悪路を、", "走者は")]


def text_width(s):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", SUB, index=0).getlength(s)


def chunks(s):
    """字幕を 1 行に収まる長さに分ける。文の終わり、読点、助詞のあとの順に切り、数と引用の頭では切らない。"""
    if "。" in s[:-1].rstrip("」"):
        i = s.index("。") + 1
        return chunks(s[:i]) + chunks(s[i:])
    for a, b in CUTS:
        if a + b in s:
            i = s.index(a + b) + len(a)
            return chunks(s[:i]) + chunks(s[i:])
    if text_width(s) <= SUB_W:
        return [s]
    best = None
    for i in range(1, len(s)):
        c, nx = s[i - 1], s[i]
        if nx in "、。」ーっゃゅょァィゥェォッャュョ" or c == "「" or (c.isascii() and nx.isascii()):
            continue
        cost = 0 if c in "、。" else 1 if c in BREAK and not "ぁ" <= nx <= "ん" else 6
        w0, w1 = text_width(s[:i]), text_width(s[i:])
        k = (cost == 6 or min(i, len(s) - i) < 5, -(-w0 // SUB_W) + -(-w1 // SUB_W), cost, abs(w0 - w1))
        best = min(best, (k, i)) if best else (k, i)
    return chunks(s[:best[1]]) + chunks(s[best[1]:])


def cues(s, start, dur, ph):
    """[[1 行の字幕, 始まり, 終わり]]。切れ目の秒は、そこまでの読みの長さを声の句の始まりに当てて決める。"""
    rows, at, ts = chunks(s), 0, [start - 0.05]
    for r in rows[:-1]:
        at += len(r)
        q = json.loads(post("audio_query", {"text": spoken(s[:at]), "speaker": SPEAKER}))
        n, seen, best = sum(len(k) for k, _ in phrases(q)), 0, None
        for k, dt in ph:
            best = min(best, (abs(seen - n), dt)) if best else (abs(seen - n), dt)
            seen += len(k)
        assert best[0] <= 2, (s[:at], best)
        ts.append(start + best[1] - 0.06)
    ts.append(start + dur + 0.25)
    assert all(b - a > 0.8 for a, b in zip(ts, ts[1:])), (rows, ts)
    return [[r, round(a, 3), round(b, 3)] for r, a, b in zip(rows, ts, ts[1:])]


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
        rows.append({"text": s, "start": round(t, 3), "dur": round(dur, 3), "phrases": m["phrases"], "kana": m["kana"],
                     "cues": cues(s, t, dur, m["phrases"])})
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

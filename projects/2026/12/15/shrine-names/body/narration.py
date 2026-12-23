"""本編のナレーションを章ごとに合成する (VOICEVOX 四国めたん ノーマル、速度 1.0)。

../script.md の章の「語り:」を読み、章ごとに次の 2 つを書く。章どうしは何も共有しない。

    body/chNN/voice/voice.wav    48 kHz ステレオ、-14 LUFS (BGM と効果音なし)
    body/chNN/voice/lines.json   行ごとの文、カナ、開始と長さ、字幕の区切り、語句の時刻

1 行ごとの合成は body/out/voice/ にキャッシュするので、語りを 1 行直して章を指定し直すと、その行だけ合成する。
VOICEVOX のユーザー辞書を使うので、合成は辞書の入ったエンジンのある機械で行う。描画には lines.json と voice.wav だけが要る。

使い方:
    python3 body/narration.py            全章
    python3 body/narration.py 3 7        第 3 章と第 7 章だけ
    python3 body/narration.py --kana     合成せず、全行の読みだけを表示する
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "out" / "voice"
URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPEAKER, SPEED, RATE = 2, 1.0, 48000
LEAD, GAP, TAIL = 0.6, 0.42, 1.0     # 章の頭、行間、章の終わりの無音 (秒)
SUB_MAX = 40                          # 字幕 1 枚の目安の字数

# 字幕の表記 → VOICEVOX に渡す表記。上から順に置き換える (数字を漢数字にする前に当てる)。
RESPELL: list[tuple[str, str]] = [          # 左は正規表現
    ("日本一", "ニッポンイチ"), ("日本", "ニホン"),
    ("鶴岡八幡宮", "ツルガオカ八幡宮"), ("八幡(?!宮)", "ハチマン"),
    ("春日", "カスガ"), ("宇迦之御魂神", "、ウカノミタマの神"),
    ("天満宮・天神社", "天満宮、天神社"), ("皇大神宮", "コウタイジングウ"), ("天祖神社", "テンソジンジャ"),
    ("伊勢の大神", "伊勢のオオカミ"), ("久伊豆神社", "ヒサイズジンジャ"),
    ("行教が宇佐", "行教が、宇佐"), ("僧・行教", "僧、行教"), ("源氏", "ゲンジ"), ("都の守り神", "ミヤコの守り神"), ("天暦", "テンリャク"),
    ("地図の上", "地図のウエ"), ("大津宿", "大津シュク"), ("書付", "カキツケ"), ("武蔵国", "ムサシノクニ"), ("勅祭", "チョクサイ"),
    ("勅令", "ちょくれい"), ("アクア色", "アクアイロ"), ("中くらい", "チュウクライ"), ("7分の1", "ナナブンノイチ"),
]
KANA_DIG = ("ゼロ", "イチ", "ニ", "サン", "ヨン", "ゴ", "ロク", "ナナ", "ハチ", "キュウ")

DIG = "〇一二三四五六七八九"


def kansuji(n: int) -> str:
    if n == 0:
        return "ゼロ"
    out = ""
    if n >= 10000:
        out, n = kansuji(n // 10000) + "万", n % 10000
    for unit, name in ((1000, "千"), (100, "百"), (10, "十")):
        q, n = divmod(n, unit)
        if q:
            out += ("" if q == 1 else DIG[q]) + name
    return out + (DIG[n] if n else "")


def written(raw: str) -> str:
    """台本の行から字幕の表記を作る (数字の前後の半角空白を詰める)。"""
    return re.sub(r"(?<=\d) | (?=\d)", "", raw).replace("年鑑令和", "年鑑 令和")


def spoken(text: str) -> str:
    s = text
    for k, v in RESPELL:
        s = re.sub(k, v, s)
    s = re.sub(r"(?<=[ぁ-ん])社(?!殿|名)", "ヤシロ", s)     # 「小さな社」の社。神社、大社、3 社の社には当たらない
    s = re.sub(r"(\d+)万(\d+)", lambda m: kansuji(int(m[1]) * 10000 + int(m[2])), s)
    s = re.sub(r"(\d+)\.(\d+)", lambda m: kansuji(int(m[1])) + "点" + (kansuji(int(m[2])) if len(m[2]) == 1 else "".join(KANA_DIG[int(c)] for c in m[2])), s)
    return re.sub(r"\d+", lambda m: kansuji(int(m[0])), s)


def script_lines() -> dict[int, list[str]]:
    out: dict[int, list[str]] = {}
    chap, inside = None, False
    for raw in (HERE.parent / "script.md").read_text(encoding="utf-8").splitlines():
        if raw.startswith("## "):
            m = re.match(r"## (\d+)\. ", raw)
            chap, inside = (int(m[1]) if m else None), False
        elif raw.strip() == "語り:":
            inside = chap is not None
        elif raw.strip().endswith(":") and not raw.startswith("- "):
            inside = False
        elif inside and (m := re.match(r"- 「(.+)」\s*$", raw)):
            out.setdefault(chap, []).append(written(m[1]))
    return out


def post(path: str, params: dict, body: dict | None = None) -> bytes:
    req = urllib.request.Request(f"{URL}/{path}?" + urllib.parse.urlencode(params), method="POST",
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def query(text: str) -> dict:
    return json.loads(post("audio_query", {"text": text, "speaker": SPEAKER}))


def segment_times(q: dict) -> list[tuple[float, float]]:
    """読点などの間で区切られたひと続きごとの (始まり, 終わり) の秒。"""
    t, out, start = float(q["prePhonemeLength"]), [], None
    for ap in q["accent_phrases"]:
        start = t if start is None else start
        t += sum((m.get("consonant_length") or 0.0) + m["vowel_length"] for m in ap["moras"])
        if ap.get("pause_mora"):
            out.append((start, t))
            t, start = t + ap["pause_mora"]["vowel_length"], None
    return out + ([(start, t)] if start is not None else [])


def weight(s: str) -> float:
    """読み上げの長さの目安 (拍の数)。かなは 1、漢字は 1.9、小さい字は 0。"""
    return sum(0.0 if c in "ゃゅょャュョ、。・『』「」" else 1.0 if "ぁ" <= c <= "ヶ" or c == "ー" else 1.9 for c in s)


def kind(c: str) -> str:
    if c in "0123456789.万千百":
        return "n"
    if "ぁ" <= c <= "ん":
        return "h"
    if "ァ" <= c <= "ヶ" or c == "ー":
        return "k"
    return "p" if c in "、。「」『』・？！" else "z"


def marks(text: str, q: dict) -> list[list]:
    """[文字の位置, 秒]。読点の間を動かない目印にして、間の中は読みの長さの目安で割る (誤差は 0.2 秒ほど)。"""
    segs = segment_times(q)
    parts = [p for p in re.split(r"[、。・『』「」]+", spoken(text)) if p]
    if len(parts) != len(segs):                     # 間の数が合わない行は、全体をひと続きとして割る
        parts, segs = ["".join(parts)], [(segs[0][0], segs[-1][1])]
    ends = [sum(weight(p) for p in parts[: k + 1]) for k in range(len(parts))]

    def at(i: int) -> float:
        w = weight(spoken(text[:i]))
        k = next((k for k, e in enumerate(ends) if w < e - 1e-6), len(ends) - 1)
        w0, (t0, t1) = (ends[k - 1] if k else 0.0), segs[k]
        return t0 + (t1 - t0) * min(1.0, (w - w0) / (ends[k] - w0))
    out, prev = [], 0.0
    for i in range(len(text)):
        if i == 0 or kind(text[i]) != "p" and kind(text[i]) != kind(text[i - 1]):
            prev = max(prev, at(i))
            out.append([i, round(prev, 3)])
    return out


def captions(text: str) -> list[int]:
    """字幕を切る位置。句点では必ず、長い文は読点で、SUB_MAX 字に近づくように切る。"""
    cuts, start = [0], 0
    for m in re.finditer(r"[^。]+。?", text):
        base = m.start()
        if base != start:
            cuts.append(base)
            start = base
        while len(text[start:m.end()]) > SUB_MAX:
            rest = text[start:m.end()]
            stops = [k + 1 for k, c in enumerate(rest[:-1]) if c in "、" and 8 <= k + 1 <= len(rest) - 6]
            if not stops:
                break
            n = -(-len(rest) // SUB_MAX)
            k = min(stops, key=lambda v: abs(v - len(rest) / n))
            start += k
            cuts.append(start)
    return cuts


def synth(text: str) -> tuple[Path, dict]:
    sp = spoken(text)
    key = hashlib.sha1(f"v3:{SPEAKER}:{SPEED}:{RATE}:{text}:{sp}".encode()).hexdigest()[:16]
    wav, meta = CACHE / f"{key}.wav", CACHE / f"{key}.json"
    if not (wav.exists() and meta.exists()):
        q = query(sp)
        q.update(speedScale=SPEED, pauseLengthScale=1.0, outputSamplingRate=RATE)
        CACHE.mkdir(parents=True, exist_ok=True)
        wav.write_bytes(post("synthesis", {"speaker": SPEAKER}, q))
        meta.write_text(json.dumps({"spoken": sp, "kana": q["kana"], "marks": marks(text, q)}, ensure_ascii=False), encoding="utf-8")
    return wav, json.loads(meta.read_text(encoding="utf-8"))


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise FileNotFoundError("ffmpeg not found in PATH")
    return exe


def build(num: int, lines: list[str]) -> float:
    out = HERE / f"ch{num:02d}" / "voice"
    out.mkdir(parents=True, exist_ok=True)
    pcm, rows, t = [b"\0\0" * int(LEAD * RATE)], [], int(LEAD * RATE) / RATE
    for k, text in enumerate(lines):
        wav, meta = synth(text)
        with wave.open(str(wav), "rb") as w:
            assert (w.getframerate(), w.getsampwidth(), w.getnchannels()) == (RATE, 2, 1)
            data = w.readframes(w.getnframes())
        dur = len(data) / 2 / RATE
        ms = meta["marks"]

        def at(i: int) -> float:
            return max((m for m in ms if m[0] <= i), key=lambda m: m[0])[1]
        rows.append({"text": text, "kana": meta["kana"], "start": round(t, 3), "dur": round(dur, 3),
                     "captions": [[i, at(i)] for i in captions(text)], "marks": ms})
        gap = int((TAIL if k == len(lines) - 1 else GAP) * RATE)
        pcm += [data, b"\0\0" * gap]
        t += dur + gap / RATE
    dry = out / "dry.wav"
    with wave.open(str(dry), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", ""))
        w.writeframes(b"".join(pcm))
    subprocess.run([ffmpeg(), "-y", "-v", "error", "-i", str(dry), "-af",
                    "pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(RATE), "-ac", "2", str(out / "voice.wav")], check=True)
    dry.unlink()
    body = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    (out / "lines.json").write_text(f'{{"total": {round(t, 3)}, "lines": [\n{body}\n]}}\n', encoding="utf-8")
    return t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("chapters", nargs="*", type=int)
    ap.add_argument("--kana", action="store_true")
    args = ap.parse_args()
    script, total = script_lines(), 0.0
    for num, lines in script.items():
        if args.chapters and num not in args.chapters:
            continue
        if args.kana:
            for i, text in enumerate(lines):
                print(f"[{num}-{i}] {text}\n      {query(spoken(text))['kana']}")
            continue
        t = build(num, lines)
        total += t
        print(f"ch{num:02d} {len(lines):2d} lines {t:6.1f} s", flush=True)
    if total:
        print(f"total {total:.1f} s ({total / 60:.2f} min)")


if __name__ == "__main__":
    main()

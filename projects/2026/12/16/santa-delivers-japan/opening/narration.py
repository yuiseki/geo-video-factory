"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The opening (Prototyping, 2026-12-16) causes the anomaly itself (地理異変探索室, 起こしてみる異変): Santa is sent to
every child in Japan in one night. The children light up, the road starts at Yonaguni, runs east through Yaeyama,
Miyako and Okinawa, and at the Daito islands leaps out over the Pacific. Where it goes, how long the whole road is and
whether twelve hours of night are enough are left as three open questions (the titles' and thumbnails' promises).

Lines are cached by their text. The kana must be read by a person for every line (the factory's rule): VOICEVOX
misreads place names and numbers. RESPELL respells only the spoken text, never the subtitle.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "voice"
VOICE, SPEED = 2, 0.95               # 四国めたん (ノーマル), the owner's choice (2026-12-15)
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
GAP = 0.45                           # quiet after each line, seconds
GAPS = {"question": 0.5, "anomaly": 0.6, "everyone": 0.9, "cells": 0.5, "start": 0.3, "east": 0.2, "leap": 1.4, "q3": 0.8}

# (key, text shown as the subtitle). The key names the cut the line belongs to (make_opening_shot.py).
LINES = [
    # the series 地理異変探索室 (the owner, 2026-12-15): this episode's anomaly is one we cause ourselves
    # the first words are the title's question (the review of 2026-12-22); the anomaly line comes second
    ("question", "サンタは、一晩で日本の子ども全員にプレゼントを届けられるのでしょうか。"),
    ("anomaly", "今夜は、こちらから日本に異変を起こして確かめます。"),
    ("everyone", "サンタに、子どものいる全部の家を一晩で回ってもらいます。"),
    # the children light up: 1 km squares of the 2020 census, 0-14 years
    ("children", "日本の子どもは、1,496万人。"),
    ("cells", "子どものいる1キロ四方のマスは、12万7,058個あります。"),
    ("one", "このマスを1つ残らず、1本の道でつなぎます。"),
    # the road, in the order the solver found it
    ("start", "出発は、日本のいちばん西の島、与那国島です。"),
    ("east", "石垣島、宮古島、そして沖縄本島へ。"),
    ("leap", "ところが、大東島まで来たところで、サンタは突然太平洋へ飛び出しました。"),
    # three open questions, each a slot on screen (the titles' promises; none answered here)
    ("q1", "この遠回りの行き先はどこなのか。"),
    ("q2", "道の長さは全部で何キロになるのか。"),
    ("q3", "そして、日本の夜12時間でサンタは間に合うのか。"),
    ("promise", "国勢調査の1キロメッシュで、実際に道を引いて確かめました。"),
]

RESPELL: dict[str, str] = {
    "1,496万人": "千四百九十六万人",
    "12万7,058個": "十二万七千五十八個",
    "1キロ四方": "一キロ四方",
    "1キロメッシュ": "一キロメッシュ",
    "1つ残らず": "ひとつ残らず",
    "1本の道": "一本の道",
    "夜12時間": "夜十二時間",
    "与那国島": "ヨナグニジマ",      # else ヨナクニトオ
    "石垣島": "イシガキジマ",        # else イシガキトオ
    "宮古島": "ミヤコジマ",          # else ミヤフルトオ
    "日本に": "にほんに",
    "日本の": "にほんの",
}


def spoken(text: str) -> str:
    for k in sorted(RESPELL, key=len, reverse=True):
        text = text.replace(k, RESPELL[k])
    return text


def post(path: str, body: bytes | None = None) -> bytes:
    req = urllib.request.Request(f"{VOICEVOX}{path}", data=body, method="POST",
                                 headers={"Content-Type": "application/json"} if body else {})
    return urllib.request.urlopen(req).read()


def phrase_starts(query: dict) -> list[tuple[str, float]]:
    """(kana, seconds from the start of the wav) for each accent phrase, so a cut can land on a word."""
    t, out = query.get("prePhonemeLength", 0.1), []
    for ap in query["accent_phrases"]:
        out.append(("".join(m["text"] for m in ap["moras"]), round(t / SPEED, 3)))
        for m in ap["moras"]:
            t += (m.get("consonant_length") or 0) + m["vowel_length"]
        if ap.get("pause_mora"):
            t += ap["pause_mora"]["vowel_length"]
    return out


def synth(text: str) -> tuple[Path, str, list]:
    s = spoken(text)
    key = hashlib.sha1(f"{VOICE}|{SPEED}|{s}".encode()).hexdigest()[:12]
    wav = OUT / f"{key}.wav"
    query = json.loads(post(f"/audio_query?{urllib.parse.urlencode({'text': s, 'speaker': VOICE})}"))
    kana = query.get("kana", "")
    phrases = phrase_starts(query)
    if not wav.exists():
        query["speedScale"] = SPEED
        wav.write_bytes(post(f"/synthesis?speaker={VOICE}", json.dumps(query).encode()))
    return wav, kana, phrases


def seconds(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    timing, t = [], 0.4
    for key, text in LINES:
        wav, kana, phrases = synth(text)
        d = seconds(wav)
        timing.append({"key": key, "text": text, "wav": str(wav.relative_to(HERE)), "start": round(t, 3),
                       "dur": round(d, 3), "phrases": phrases})
        print(f"{t:6.2f} {d:5.2f}  {text}\n              {kana}")
        t += d + GAPS.get(key, GAP)
    (OUT / "timing.json").write_text(json.dumps({"total": round(t, 3), "lines": timing}, ensure_ascii=False, indent=1))
    print(f"total {t:.2f} s")


if __name__ == "__main__":
    main()

"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The opening lifts, drops and lifts again (the owner, 2026-12-15): the expressways should reach the Moon; they do not,
not even once round the Earth; but there are more roads than the expressways, so peel them all off and join them.
The distance to the Moon is not given (the owner): the Earth and the Moon to scale say it without a number.

Lines are cached by their text. The kana must be read by a person for every line (the factory's rule): VOICEVOX
misreads place names and numbers. RESPELL respells only the words VOICEVOX was heard to misread.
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
GAPS = {"roads": 0.5, "anomaly": 0.8, "lap": 0.9, "all": 0.7}   # breaths: into the junction, after the drop, before the Moon

# (key, text shown as the subtitle). The key names the cut the line belongs to (make_opening_shot.py).
LINES = [
    # the second of two parts: where the first (stack-tokyo-buildings) ended, the Earth and the Moon to one scale
    ("recap", "前編では、東京の建物を全部積み上げましたが、月には届きませんでした。"),
    ("roads", "では、建物ではなく、道路ならどうでしょう。"),
    # the series 地理異変探索室 (the owner, 2026-12-15): this episode's anomaly is one we cause ourselves, said plainly
    ("anomaly", "今日は、こちらから日本に異変を起こします。道路を地図から剥がして、1本につなぎます。"),
    # up: the expressways look long enough
    ("network", "日本中に張りめぐらされた、高速道路。"),
    ("ask", "この高速道路を、全部つなげて1本の道にしたら、建物では届かなかった月にも、行けるはずです。"),
    ("peel", "では、高速道路を地図から剥がして、1本につないでみましょう。"),
    # down
    ("total", "あれ？ 高速道路は、全部つなげても、9,201キロメートルしかありません。"),
    ("lap", "月どころか、地球を1周することもできませんでした。"),
    # up again, held back
    ("but", "でも、あきらめるのは、まだ早いです。日本の道は、高速道路だけではありません。"),
    ("kinds", "国道、都道府県道、そして、家の前の細い道。"),
    ("all", "日本の道を、全部剥がして、つないでしまいましょう。"),
    ("where", "建物では届かなかった月に、日本のすべての道をつないだ1本の道なら、届くでしょうか。"),
    ("promise", "国の統計とOpenStreetMapで、日本の道の長さを、全部数えました。"),
]

RESPELL: dict[str, str] = {
    "9,201キロメートル": "九千二百一キロメートル",
    "日本中": "ニホンジュウ",            # else ニッポンチュウ
    "日本のすべての": "ニホンのすべての",  # にほんの split it as ニ/ホンノ
    "日本の": "にほんの",                # else ニッポンノ
    "日本に": "にほんに",                # else ニッポンニ
    "OpenStreetMap": "オープンストリートマップ",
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

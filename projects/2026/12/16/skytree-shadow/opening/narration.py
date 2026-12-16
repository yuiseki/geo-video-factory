"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The opening (skytree-shadow), an episode of the series 「地理異変探索室」 (an anomaly of one day, docs/plans/
monetization.md 18-23): on the winter solstice the shadow of Tokyo Skytree crosses the city and fades away partway.
The geometric shadow reaches a ridge in Saitama 65 km away; the dark shadow one sees ends far short of it; the tip
races like a Shinkansen just after sunrise. The reason (the sun is a disc, the tower is thin) is kept for the
closing line, and the visible length (about 15 km) for the body.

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

# (key, text shown as the subtitle). The key names the cut the line belongs to (compose.py).


GAPS = {"tower": 0.5, "far": 0.5, "fade": 0.6, "speed": 0.5, "calc": 0.5}   # a breath before each turn

# (key, text shown as the subtitle). The key names the cut the line belongs to (compose.py).
LINES = [
    ("anomaly", "冬至の東京に、年に一度の異変が起きます。"),
    ("tower", "東京でいちばん高い塔、スカイツリーの影が、街を横切り、途中で消えるのです。"),
    ("far", "高さ634mの塔なら、冬至の朝、影の先は、埼玉県の山まで、65kmも伸びるはずです。"),
    ("fade", "ところが、目に見える黒い影は、ずっと手前で、ぼやけて消えてしまいます。"),
    ("speed", "しかも、日の出の直後、影の先は、新幹線のような速さで、街を駆け抜けます。"),
    ("calc", "冬至の一日の太陽と、地形と、地球の丸みから、影を計算しました。"),
    ("promise", "スカイツリーの影が、途中で消える異変を、追いかけていきましょう。"),
]

RESPELL: dict[str, str] = {
    "634m": "634メートル",          # else ロッピャクサンジュウヨンエム
    "年に一度": "ネンにイチド",      # else トシニイチド (ネンニイチド is split ネン/ニイチドノ)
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

"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The voice is 四国めたん (ノーマル) (the owner, 2026-12-15). Lines are cached by their text. The kana of every line
must be read by a person (the factory's rule). RESPELL respells only the words VOICEVOX was heard to misread.

The series 地理異変探索室 (docs/plans/monetization.md 18-23): the opening shows one anomaly first, the 44 km circle
(diameter 43.6 km at 1 km cells, the national first), seen close from the air so the place cannot be told.
What the opening promises and what it keeps back: more than half of Japan's land has nobody living on it (52.4% of
the land lies in uninhabited 1 km cells, 2020 census), a circle is grown in the blank until it touches a person
(the real Tokyo first, 5.2 km, not named as such), the naive guesses (Aokigahara, the Southern Alps) are both wrong,
and the circles hold sunken villages and closed mines. Where the largest circle is (the Hidaka range) is the video's answer and is not shown.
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
VOICE, SPEED = 2, 1.0                # 四国めたん ノーマル
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
GAP = 0.4
GAPS = {"anomaly": 0.5, "diameter": 0.8, "guess": 0.9, "neither": 0.7}   # a breath before the answer, and after it

# (key, subtitle). The key names the cut the line belongs to (compose.py).
LINES = [
    ("anomaly", "日本地図に、異変があります。"),
    ("diameter", "直径44キロメートルの円の中に、誰も住んでいません。"),
    ("half", "そもそも日本の陸地の、半分以上には、誰も住んでいません。"),
    ("paint", "赤いのは、人の住む1キロ四方のマスです。"),
    ("grow", "この空白に、誰も住んでいない、できるだけ大きな円を描いてみましょう。"),
    ("guess", "その円は、富士の樹海でしょうか。それとも、南アルプスでしょうか。"),
    ("neither", "実は、どちらでもありませんでした。"),
    ("inside", "そして円の中には、湖に沈んだ村や、閉山した鉱山の跡が、眠っていました。"),
]

RESPELL: dict[str, str] = {
    "2020年": "にせんにじゅうねん",
    "1キロ四方": "いちキロしほう",
    "直径44キロメートル": "ちょっけいよんじゅうよんキロメートル",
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
    timing, t = [], 0.6
    for key, text in LINES:
        wav, kana, phrases = synth(text)
        d = seconds(wav)
        timing.append({"key": key, "text": text, "wav": str(wav.relative_to(HERE)), "start": round(t, 3),
                       "dur": round(d, 3), "phrases": phrases})
        print(f"{t:6.2f} {d:5.2f}  {text}\n              {kana}")
        t += d + GAPS.get(key, GAP)
    (OUT / "timing.json").write_text(json.dumps({"total": round(t + 1.2, 3), "lines": timing},
                                                ensure_ascii=False, indent=1))
    print(f"total {t + 1.2:.2f} s")


if __name__ == "__main__":
    main()

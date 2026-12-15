"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The voice is 四国めたん (ノーマル) (the owner, 2026-12-15). Lines are cached by their text. The kana of every line
must be read by a person (the factory's rule). RESPELL respells only the words VOICEVOX was heard to misread.

The series 地理異変探索室 (docs/plans/monetization.md 23): the opening shows one anomaly first, here the divide
crossing the edge of an airport (New Chitose; the airport is not named, and that it is the lowest point of the
line is kept back). What the opening promises and what it keeps back: the line that splits Japan's rain between the two seas is drawn
from Soya to Sata (the factory's own basins), it passes 5 km from the Sea of Japan north of Lake Biwa (where that
rain goes is kept back), the place signposted as the lowest divide (Ishiu, Tamba) is not the lowest on the line
(where the lowest is, Chitose, is kept back), and the population split of the two sides is asked, not answered.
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
GAPS = {"anomaly": 0.7, "where": 0.9, "not": 0.8}   # a breath after each open question

# (key, subtitle). The key names the cut the line belongs to (compose.py).
LINES = [
    ("anomaly", "空港のすぐそばに、異変があります。ここに降った雨は、2つの海に分かれます。"),
    ("line", "あなたの家の雨は、どちらの海へ行くのか。雨の行き先が分かれる線を、日本列島に引きました。"),
    ("biwa", "この線は、ときに海のすぐそばを通ります。琵琶湖の北の山から日本海までは、たった5キロ。"),
    ("where", "では、この山に降った雨は、どこの海へ行くのでしょう。"),
    ("sign", "兵庫県丹波市には、日本一低い分水界、と案内される場所があります。"),
    ("not", "ところが、この線の上を全部測ると、いちばん低い所は、ここではありませんでした。"),
    ("count", "では、日本海側と太平洋側に住む人は、何対何なのでしょうか。"),
]

RESPELL: dict[str, str] = {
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

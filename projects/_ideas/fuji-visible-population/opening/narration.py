"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The opening (fuji-visible-population), an episode of the series 「地理異変探索室」 (a "found" anomaly, docs/plans/
monetization.md 18-23): a real photo of Fuji over Tokyo, the hook (what share of the people of Japan live where the
summit can be seen), the naive guess (nearer is better), then the anomaly: 愛川町, 56 km away, cannot see it; 伊勢市,
208 km away, mostly can. The reason (the mountains in front) is kept for the closing line. The promise is to visit
the towns. The answer (30.7%) is kept for the body.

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
GAPS = {"near": 0.5, "anomaly": 0.5, "ise": 0.6, "calc": 0.5}   # a breath before each turn

# (key, text shown as the subtitle). The key names the cut the line belongs to (compose.py).
LINES = [
    ("tokyo", "東京のビルの向こうに、富士山が見えます。"),
    ("ask", "富士山の山頂が見える場所に、日本人の何割が住んでいるのでしょうか。"),
    ("near", "富士山に近い町ほど、よく見えそうですね。"),
    ("anomaly", "ところが、富士山のまわりには、異変があります。"),
    ("aikawa", "富士山まで56kmしか離れていないのに、神奈川県愛川町からは、富士山の山頂が見えません。"),
    ("ise", "反対に、208kmも離れているのに、三重県伊勢市の多くの場所からは、富士山が見えます。"),
    ("calc", "地形と、地球の丸みまで入れて、富士山が見える場所を、日本中で計算しました。"),
    ("promise", "近いのに見えない町と、遠いのに見える町。富士山のまわりの異変を、訪ねていきましょう。"),
]

RESPELL: dict[str, str] = {
    "日本人": "ニホンジン",          # else ニッポンジン
    "富士山まで": "フジサンまで",    # else フジヤママデ
    "日本中": "ニホンジュウ",        # else ニッポンチュウ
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

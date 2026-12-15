"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The opening starts from a real sign in Nishiwaki ("the navel of Japan", where 135 E and 35 N cross), doubts it,
then measures the centre of Japan seven ways from where the 126 million people live: the centres scatter to Gifu,
Nagano, Shizuoka and the sea, never Tokyo. The half circle and the hundred years are held back for the body.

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
VOICE, SPEED = 52, 0.95              # 雀松朱司, the channel's narrator
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
GAP = 0.45                           # quiet after each line, seconds
GAPS = {"doubt": 0.8, "count": 0.6, "sea": 0.7, "anomaly": 0.5, "seven": 0.8, "tokyo": 0.8}   # breaths after the turns

# (key, text shown as the subtitle). The key names the cut the line belongs to (compose.py).
LINES = [
    # the claim, on a real sign
    ("sign", "兵庫県西脇市に、こんな看板があります。"),
    ("navel", "ここは、東経135度と北緯35度が交わる、日本のへそ。"),
    ("claim", "西脇市は、日本の中心を名乗っています。"),
    ("doubt", "でも、日本の中心は、本当にここでしょうか。"),
    # the lights are people
    ("lights", "この光は、日本人が住んでいる場所です。"),
    ("count", "1億2614万人の住む場所から、日本の中心を、7つの測り方で、計算してみました。"),
    # the answers scatter
    ("land", "すると、日本の中心は、岐阜県にも、長野県にも、静岡県にも、"),
    ("sea", "そして、海の上にも、なりました。"),
    # the series' anomaly, said over the seven pins
    ("anomaly", "日本地図に、異変があります。"),
    ("seven", "日本の中心が、7か所もあるのです。"),
    ("tokyo", "東京は、7つのどれにも、なりませんでした。"),
    # what is held back for the body
    ("circle", "日本人の半分が入る、いちばん小さな円は、どこにあるでしょうか。"),
    ("move", "そして、日本の中心は、この100年で、どう動いてきたのでしょうか。"),
]

RESPELL: dict[str, str] = {
    "日本人": "ニホンジン",
    "日本地図": "にほんちず",           # else ニッポンチズ
    "日本の": "にほんの",                # else ニッポンノ
    "135度": "ひゃくさんじゅうご度",
    "35度": "さんじゅうご度",
    "100年": "ひゃくねん",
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

"""The opening's narration: synthesize each line with VOICEVOX, report its length and the kana it was read as.

    python3 narration.py            # writes out/voice/<hash>.wav and out/voice/timing.json, prints the kana

The voice is 四国めたん (ノーマル) (the owner, 2026-12-15). Lines are cached by their text. The kana of every line
must be read by a person (the factory's rule). RESPELL respells only the words VOICEVOX was heard to misread.

What the opening promises and what it keeps back: the tower is built one building at a time and passes the
landmarks up to the edge of space (100 km) with only about 11,000 of the 1.87 million buildings used. Where the
whole tower ends (GPS orbits, short of the Moon) and what it is made of (houses) are the video's answers.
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
GAPS = {"space": 0.8, "few": 0.7}    # a breath at the edge of space, and before the Earth and the Moon

# (key, subtitle). The key names the cut the line belongs to (compose.py).
LINES = [
    ("count", "東京23区には、高さの分かる建物が、187万件あります。"),
    ("kinds", "超高層ビルも、駅前の商店も、路地の奥の小さな建物も。"),
    ("stack", "今日は、こちらから東京に異変を起こします。この187万件の建物を、1棟ずつ、縦に積み上げます。"),
    ("pass", "塔は、東京タワーを越え、スカイツリーを越え、富士山も、エベレストも越えていきます。"),
    ("space", "そして塔は、宇宙の入口と言われる、高さ100キロメートルに届きました。"),
    ("few", "ところが、ここまでに積んだ建物は、まだ1万1千棟。187万件の、1パーセントにもなりません。"),
    ("where", "では、187万件を全部積んだら、この塔は、どこまで届くのでしょうか。"),
    ("moon", "この塔は、まさか、月まで届いてしまうのでしょうか。"),
    ("promise", "国の3D都市モデル、PLATEAUで、187万件の高さを、全部足しました。"),
]

RESPELL: dict[str, str] = {
    "東京23区": "東京にじゅうさんく",
    "187万件": "ヒャクハチジュウナナマンケン",
    "1万1千棟": "いちまんいっせんとう",
    "1棟ずつ": "いっとうずつ",
    "100キロメートル": "ひゃくキロメートル",
    "1パーセント": "いちパーセント",
    "3D都市モデル": "スリーディー都市モデル",
    "PLATEAU": "プラトー",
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

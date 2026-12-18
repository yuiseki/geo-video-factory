"""冒頭の語り: VOICEVOX で 1 文ずつ合成し、長さと読み (カナ) を出す。

    python3 narration.py            # out/voice/<hash>.wav と out/voice/timing.json を書き、カナを表示する

声は四国めたん (ノーマル、ID 2、持ち主の指定)。文は本文ごとにキャッシュする。全行のカナを人が読む (工場の決まり)。
RESPELL は、VOICEVOX が読み違えた語だけを言い換える。

シリーズ「地理異変探索室」(docs/plans/monetization.md の 23): 冒頭で異変を 1 つ見せる (福岡の街のビルの頭が、
見えない面にそろう)。答え (空港、航空法) は冒頭では言わない。結びで「異変の理由は、空港でした」と言う。
冒頭で渡す報酬: 面の形 (平らな所と坂)、平らな面の下の 5,125 棟のうち 1 m 以上はみ出すのは 44 棟、
福岡でいちばん高いタワーたちが坂に頭を当てること。取っておくもの: 面の正体、坂の中心、ほかの都市。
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
GAPS = {"anomaly": 0.6, "face": 0.9, "flat": 4.0, "over": 0.8, "slope": 0.8}   # flat の後の 4 秒: 黒い板が上がって往復する (語りなし)

# (key, 字幕)。key はその文の画 (compose.py) の名前。
LINES = [
    ("anomaly", "福岡の街に、異変があります。"),
    ("face", "ビルの頭が、見えない面に、そろっています。"),
    ("measure", "この街の建物、26万棟の高さを、1棟ずつ調べました。"),
    ("flat", "平らな面の下にある、高さ20メートル以上のビルは、5125棟。"),
    ("over", "面から1メートル以上はみ出すのは、44棟だけでした。"),
    ("slope", "面は、ある所から、坂になって上がっていきます。福岡でいちばん高いタワーたちも、この坂に、頭を当てています。"),
    ("what", "この見えない面の正体は、何なのでしょうか。"),
]

RESPELL: dict[str, str] = {
    "26万棟": "26万とう",          # 棟を「ムネ」と読む
    "1棟ずつ": "いっとうずつ",
    "5125棟": "5125とう",
    "44棟": "44とう",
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
